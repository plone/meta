from unittest.mock import patch

import pytest
import subprocess
import tomlkit


class TestCommitAndPush:
    @patch("plone.meta.config_package.call")
    def test_no_commit_when_commit_false(self, mock_call_fn, package_config):
        package_config.args.commit = False
        package_config.commit_and_push(["file1.txt"])
        mock_call_fn.assert_not_called()

    @patch("plone.meta.config_package.call")
    def test_commits_files(self, mock_call_fn, package_config):
        package_config.args.commit = True
        package_config.args.push = False
        package_config.commit_and_push(["file1.txt", "file2.txt"])
        assert mock_call_fn.call_count == 2  # git add + git commit

    @patch("plone.meta.config_package.call")
    def test_commits_and_pushes(self, mock_call_fn, package_config):
        package_config.args.commit = True
        package_config.args.push = True
        package_config.commit_and_push(["file1.txt"])
        assert mock_call_fn.call_count == 3  # git add + git commit + git push


class TestGhaWorkflows:
    def test_returns_empty_for_non_github(self, package_config):
        package_config.is_github = False
        assert package_config.gha_workflows() == []

    def test_creates_workflow_files(self, package_config):
        result = package_config.gha_workflows()
        assert len(result) >= 2  # at least meta.yml and dependabot.yml
        workflows_dir = package_config.path / ".github" / "workflows"
        meta_workflow_file = workflows_dir / "meta.yml"

        assert (package_config.path / ".github" / "dependabot.yml").exists()
        assert meta_workflow_file.exists()
        meta_ci = meta_workflow_file.read_text()
        assert meta_ci.count(".yml@2.x") == 5  # all jobs are added

    def test_validate_custom_jobs(self, package_config):
        meta_config = package_config.path / ".meta.toml"
        data = meta_config.read_text()
        meta_config.write_text(
            f'{data}\n\n[github]\njobs = ["one", "two", "circular"]\n'
        )
        # reload configuration
        package_config.meta_cfg = package_config._read_meta_configuration()

        package_config.gha_workflows()
        workflow_file = package_config.path / ".github" / "workflows" / "meta.yml"
        meta_ci = workflow_file.read_text()
        assert meta_ci.count(".yml@2.x") == 1  # only the circular job is added

    def test_pull_requests_from_forks_only(self, package_config):
        package_config.gha_workflows()
        workflows_dir = package_config.path / ".github" / "workflows"
        condition = (
            "if: github.event_name != 'pull_request' || "
            "github.event.pull_request.head.repo.full_name != "
            "github.event.pull_request.base.repo.full_name"
        )
        meta_ci = (workflows_dir / "meta.yml").read_text()
        assert "\n  pull_request:\n" in meta_ci
        assert meta_ci.count(condition) == meta_ci.count(".yml@2.x")
        test_matrix = (workflows_dir / "test-matrix.yml").read_text()
        assert "\n  pull_request:\n" in test_matrix
        assert test_matrix.count(condition) == 1


class TestAutoUpdate:
    def _set_github_option(self, package_config, line):
        meta_config = package_config.path / ".meta.toml"
        data = meta_config.read_text()
        meta_config.write_text(f"{data}\n\n[github]\n{line}\n")
        package_config.meta_cfg = package_config._read_meta_configuration()

    def test_enabled_by_default(self, package_config):
        package_config.gha_workflows()
        github = package_config.path / ".github"
        auto_update = (github / "workflows" / "auto-update.yml").read_text()
        assert "plone/meta/.github/workflows/auto-update.yml@2.x" in auto_update
        assert "schedule:" in auto_update
        assert "concurrency:" in auto_update
        dependabot = (github / "dependabot.yml").read_text()
        assert 'interval: "monthly"' in dependabot
        assert "open-pull-requests-limit" not in dependabot

    def test_ignores_ref(self, package_config):
        # Releases before this one do not have the reusable workflow.
        self._set_github_option(package_config, 'ref = "2.13.1"')
        package_config.gha_workflows()
        workflows = package_config.path / ".github" / "workflows"
        assert "auto-update.yml@2.x" in (workflows / "auto-update.yml").read_text()
        assert "@2.13.1" in (workflows / "meta.yml").read_text()

    def test_disabled(self, package_config):
        self._set_github_option(package_config, "auto_config_package = false")
        package_config.gha_workflows()
        github = package_config.path / ".github"
        assert not (github / "workflows" / "auto-update.yml").exists()
        dependabot = (github / "dependabot.yml").read_text()
        assert 'interval: "weekly"' in dependabot

    def test_schedule_from_package_name(self, package_config):
        schedule = package_config.auto_config_package_schedule
        minute, hour, *_rest, day = schedule["cron"].split()
        assert day == "6"
        assert 1 <= int(minute) <= 59
        assert 4 <= int(hour) <= 15
        assert schedule == package_config.auto_config_package_schedule
        package_config.gha_workflows()
        workflow_file = (
            package_config.path / ".github" / "workflows" / "auto-update.yml"
        )
        content = workflow_file.read_text()
        assert f'cron: "{schedule["cron"]}"' in content
        assert f"Every Saturday at {schedule['time']} UTC" in content

    def test_schedule_differs_per_package(self, package_config):
        crons = set()
        for name in ("plone.api", "plone.batching", "Products.CMFPlone"):
            package_config.server_url = f"https://github.com/plone/{name}"
            crons.add(package_config.auto_config_package_schedule["cron"])
        assert len(crons) == 3

    def test_schedule_same_for_all_urls(self, package_config):
        crons = set()
        for url in (
            "https://github.com/plone/plone.api",
            "https://github.com/plone/plone.api.git",
            "git@github.com:plone/plone.api.git",
            "git@github.com:plone.api.git",
        ):
            package_config.server_url = url
            crons.add(package_config.auto_config_package_schedule["cron"])
        assert len(crons) == 1

    @pytest.mark.parametrize("state", ["committed", "modified", "untracked"])
    def test_disabled_removes_generated_file(self, package_config, state):
        def git(*args):
            identity = ("-c", "user.name=Test", "-c", "user.email=test@example.org")
            subprocess.run(
                ["git", *identity, *args], cwd=package_config.path, check=True
            )

        git("init", "-q")
        package_config.gha_workflows()
        workflow = package_config.path / ".github" / "workflows" / "auto-update.yml"
        if state != "untracked":
            git("add", ".github")
            git("commit", "-q", "--no-verify", "-m", "Add workflows")
        if state == "modified":
            workflow.write_text(workflow.read_text() + "# changed\n")
        del package_config.auto_config_package  # cached
        self._set_github_option(package_config, "auto_config_package = false")
        package_config.gha_workflows()
        assert not workflow.exists()

    def test_disabled_keeps_own_file(self, package_config):
        workflows = package_config.path / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (workflows / "auto-update.yml").write_text("name: My own workflow\n")
        self._set_github_option(package_config, "auto_config_package = false")
        with patch("plone.meta.config_package.call") as call:
            package_config.gha_workflows()
        call.assert_not_called()

    @pytest.mark.parametrize("value", ['"false"', "0"])
    def test_warns_when_not_a_boolean(self, package_config, capsys, value):
        self._set_github_option(package_config, f"auto_config_package = {value}")
        assert package_config.auto_config_package is True
        assert "must be `true` or `false`" in capsys.readouterr().out

    def test_not_for_gitlab(self, package_config):
        package_config.is_github = False
        assert package_config.auto_config_package is False

    def test_pre_commit_schedule(self, package_config):
        package_config.pre_commit_config()
        config = (package_config.path / ".pre-commit-config.yaml").read_text()
        assert "autoupdate_schedule: quarterly" in config

    def test_pre_commit_schedule_disabled(self, package_config):
        self._set_github_option(package_config, "auto_config_package = false")
        package_config.pre_commit_config()
        config = (package_config.path / ".pre-commit-config.yaml").read_text()
        assert "autoupdate_schedule: monthly" in config


class TestGitlabCi:
    def test_returns_empty_for_non_gitlab(self, package_config):
        package_config.is_gitlab = False
        assert package_config.gitlab_ci() == []

    def test_creates_files(self, package_config):
        package_config.is_gitlab = True
        result = package_config.gitlab_ci()
        assert result
        assert (package_config.path / ".gitlab-ci.yml").exists()


class TestMinimalConfigFiles:
    def test_editorconfig(self, package_config):
        result = package_config.editorconfig()
        assert result
        assert (package_config.path / ".editorconfig").exists()

    def test_gitignore(self, package_config):
        result = package_config.gitignore()
        assert result
        assert (package_config.path / ".gitignore").exists()

    def test_precommit(self, package_config):
        result = package_config.pre_commit_config()
        assert result
        pre_commit_file = package_config.path / ".pre-commit-config.yaml"
        assert pre_commit_file.exists()
        assert "tox.ini" in pre_commit_file.read_text()

    def test_precommit_no_test_matrix(self, package_config):
        meta_config = package_config.path / ".meta.toml"
        data = meta_config.read_text()
        meta_config.write_text(f"{data}\n\n[tox]\nuse_test_matrix = false\n")
        # reload configuration
        package_config.meta_cfg = package_config._read_meta_configuration()

        result = package_config.pre_commit_config()
        assert result
        pre_commit_file = package_config.path / ".pre-commit-config.yaml"
        assert pre_commit_file.exists()
        assert "tox.ini" not in pre_commit_file.read_text()

    def test_precommit_use_setup_py(self, package_config):
        setup_py = package_config.path / "setup.py"
        setup_py.touch()

        result = package_config.pre_commit_config()
        assert result
        pre_commit_file = package_config.path / ".pre-commit-config.yaml"
        assert pre_commit_file.exists()
        assert "setup.py" in pre_commit_file.read_text()

    def test_tox(self, package_config):
        result = package_config.tox()
        assert result
        assert (package_config.path / "tox.ini").exists()

    def test_flake8(self, package_config):
        result = package_config.flake8()
        assert result
        assert (package_config.path / ".flake8").exists()


class TestPyproject:
    def test_minimal_files(self, package_config):
        pyproject_file_path = package_config.path / "pyproject.toml"
        result = package_config.pyproject_toml()
        assert len(result) == 1
        text = pyproject_file_path.read_text()
        assert len(text.splitlines()) > 50

    def test_if_news_folder_exists(self, package_config):
        (package_config.path / "news").mkdir(parents=True, exist_ok=True)
        result = package_config.pyproject_toml()
        assert len(result) == 1
        assert (package_config.path / "news" / ".gitkeep").exists()

    def test_if_changes_md_exists(self, package_config):
        (package_config.path / "news").mkdir(parents=True, exist_ok=True)
        (package_config.path / "CHANGES.md").touch()
        result = package_config.pyproject_toml()
        assert len(result) == 2
        assert (package_config.path / "news" / ".changelog_template.jinja").exists()

    def test_plone_mappings_included_by_default(self, package_config):
        pyproject_file_path = package_config.path / "pyproject.toml"
        package_config.pyproject_toml()
        text = pyproject_file_path.read_text()
        assert "[tool.dependencychecker]" in text
        assert "Zope = [" in text
        assert "'Products.CMFCore'" in text

    def test_plone_mappings_can_be_disabled(self, package_config):
        """The Zope and Plone mappings are noise for a package used outside the
        Zope world, so `plone_mappings = false` leaves them out while keeping the
        section itself available for the package's own mappings.
        """
        package_config.meta_cfg["pyproject"]["plone_mappings"] = False
        pyproject_file_path = package_config.path / "pyproject.toml"
        package_config.pyproject_toml()
        text = pyproject_file_path.read_text()
        assert "[tool.dependencychecker]" in text
        assert "Zope = [" not in text
        assert "'Products.CMFCore'" not in text

    def test_plone_mappings_disabled_keeps_custom_mappings(self, package_config):
        package_config.meta_cfg["pyproject"]["plone_mappings"] = False
        package_config.meta_cfg["pyproject"]["dependencies_mappings"] = [
            "gitpython = ['git']",
        ]
        pyproject_file_path = package_config.path / "pyproject.toml"
        package_config.pyproject_toml()
        text = pyproject_file_path.read_text()
        assert "Zope = [" not in text
        assert "gitpython = ['git']" in text

    def test_metadata_is_kept(self, package_config):
        pyproject_file_path = package_config.path / "pyproject.toml"
        text = [
            "# START-MARKER-MANUAL-CONFIG",
            "[project]",
            'name="random-project"',
            "# END-MARKER-MANUAL-CONFIG",
        ]
        pyproject_file_path.write_text("\n".join(text))
        package_config.pyproject_toml()
        final_toml_text = pyproject_file_path.read_text()
        assert len(final_toml_text.splitlines()) > len(text)
        for line in text:
            assert line in final_toml_text

    @pytest.mark.parametrize("use_test_matrix", [True, False])
    def test_update_classifiers(self, package_config, use_test_matrix):
        pyproject_file_path = package_config.path / "pyproject.toml"
        text = [
            "# START-MARKER-MANUAL-CONFIG",
            "[project]",
            'name="random-project"',
            "classifiers = [",
            '    "Framework :: Plone :: 5.2",',
            '    "Framework :: Plone :: Addon",',
            "]",
            "# END-MARKER-MANUAL-CONFIG",
        ]
        pyproject_file_path.write_text("\n".join(text))
        # set a specific test matrix to ensure test stability
        package_config.meta_cfg["tox"]["test_matrix"] = {
            "6.2": ["3.14"],
            "6.1": ["3.13"],
        }
        package_config.meta_cfg["tox"]["use_test_matrix"] = use_test_matrix
        package_config.pyproject_toml()
        final_toml_text = pyproject_file_path.read_text()
        classifiers = tomlkit.parse(final_toml_text)["project"]["classifiers"]
        expected = {
            "Framework :: Plone :: Addon",
            "Programming Language :: Python :: 3.13",
            "Programming Language :: Python :: 3.14",
        }
        if use_test_matrix:
            expected.update(
                {
                    "Framework :: Plone",
                    "Framework :: Plone :: 6.1",
                    "Framework :: Plone :: 6.2",
                }
            )
            assert classifiers == sorted(expected)
        else:
            expected.add("Framework :: Plone :: 5.2")
            assert sorted(classifiers) == sorted(expected)
        package_config.pyproject_toml()
        assert pyproject_file_path.read_text() == final_toml_text


class TestSetuptoolsUpperBound:
    @pytest.mark.parametrize(["is_native", "expected"], [[True, "82"], [False, "83"]])
    def test_native_namespace(self, package_config, is_native, expected):
        if is_native:
            folder = package_config.path / "src" / "plone"
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "__init__.py").write_text("\ndeclare_namespace(__name__)\n")
        result = package_config._setuptools_upper_bound()
        assert result == expected


class TestMinimalPythonVersion:
    @pytest.mark.parametrize(
        ["matrix", "output"],
        [
            [None, "3.9"],
            [{"6.0": ["*"]}, "3.9"],
            [{"6.1": ["*"]}, "3.10"],
            [{"6.2": ["*"]}, "3.11"],
            [{"6.2": ["3.13"]}, "3.13"],
            [{"6.2": ["3.13"], "6.1": ["3.9"]}, "3.9"],
            [{"6.2": ["3.13", "3.10"], "5.2": ["3.8"]}, "3.8"],
            [{"6.2": ["pypy3.10", "3.11"]}, "3.11"],
        ],
    )
    def test_python_version(self, package_config, matrix, output):
        if matrix:
            package_config.meta_cfg["tox"]["test_matrix"] = matrix

        result = package_config._minimal_python_version()
        assert result == output


class TestMaximalPythonVersion:
    @pytest.mark.parametrize(
        ["matrix", "output"],
        [
            [None, "3.15"],
            [{"6.0": ["*"]}, "3.13"],
            [{"6.1": ["*"]}, "3.13"],
            [{"6.2": ["*"]}, "3.15"],
            [{"6.2": ["3.13"]}, "3.13"],
            [{"6.2": ["3.13"], "6.1": ["3.9"]}, "3.13"],
            [{"6.2": ["3.13", "3.10"], "5.2": ["3.8"]}, "3.13"],
            [{"6.2": ["pypy3.10", "3.11"]}, "3.11"],
        ],
    )
    def test_python_version(self, package_config, matrix, output):
        if matrix:
            package_config.meta_cfg["tox"]["test_matrix"] = matrix

        result = package_config._maximum_python_version()
        assert result == output


class TestHandleGhActions:
    def test_returns_empty_when_disabled(self, package_config):
        package_config.meta_cfg["tox"]["use_test_matrix"] = False
        result = package_config.handle_gh_actions()
        assert result == []

    def test_default_matrix_generates_combinations(self, package_config):
        result = package_config.handle_gh_actions()
        assert "plone62" in result
        assert "plone61" in result

    def test_runner_override_for_plone60(self, package_config):
        package_config.meta_cfg["tox"]["test_matrix"] = {
            "6.1": ["3.10"],
            "6.0": ["3.9"],
        }
        result = package_config.handle_gh_actions()
        assert '["3.10", "6.1 on py3.10", "py310-plone61"]' in result
        assert '["3.9", "6.0 on py3.9", "py39-plone60", "ubuntu-24.04"]' in result


class TestGitlabTestingMatrix:
    def test_default_matrix(self, package_config):
        result = package_config._gitlab_testing_matrix("")
        assert "testing_matrix" in result
        assert len(result["testing_matrix"]) > 0

    def test_missing_image_raises(self, package_config):
        package_config.meta_cfg["tox"]["test_matrix"] = {"6.2": ["9.99"]}
        with pytest.raises(ValueError, match="no Docker image"):
            package_config._gitlab_testing_matrix({"9.99": None})
