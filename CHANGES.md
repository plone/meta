# Changelog

<!--
   You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/plone/plone.releaser/blob/master/ADD-A-NEWS-ITEM.rst
-->

<!-- towncrier release notes start -->

## 2.15.0 (2027-01-02)


### New features:

- Sync Plone trove classifiers (in pyproject.toml) with what is defined in the test matrix @gforcada [#452](https://github.com/plone/meta/issues/452)


### Bug fixes:

- Run the `meta.yml` and `test-matrix.yml` jobs on pull requests from forks again.
  Since 2.6.0 they ran only on push, so a pull request from a fork showed no checks and could be merged untested.
  Pull requests from branches in the repository itself still run once, on push.
  @jladage [#372](https://github.com/plone/meta/issues/372)
- Run the Plone 6.0 test jobs on `ubuntu-24.04` instead of `ubuntu-latest`.
  Its old robotframework-browser cannot install Chromium on Ubuntu 26.04.
  @mauritsvanrees 

## 2.14.0 (2026-12-10)


### New features:

- Add an `auto-update.yml` workflow that runs `config-package` every Saturday from the latest plone.meta release and opens a pull request with the changes.
  With it, pre-commit.ci updates quarterly and Dependabot monthly.
  Disable it with `auto_config_package = false` in the `[github]` section of `.meta.toml`.
  @jladage [#429](https://github.com/plone/meta/issues/429)

## 2.13.2 (2026-12-07)


### Bug fixes:

- Bump `zpretty` version to avoid namespaces gone missing @gforcada 

## 2.13.1 (2026-11-17)


### Bug fixes:

- Ignore circular dependencies that do not involve the package under test @gforcada 

## 2.13.0 (2026-11-16)


### New features:

- Add Python 3.15 support on Plone 6.3 and 6.2, drop Python 3.10 on Plone 6.2 @gforcada [#python-versions](https://github.com/plone/meta/issues/python-versions)
- Update trove classifiers to match the python test matrix @gforcada [#381](https://github.com/plone/meta/issues/381)
- Reuse the `actions/setup_uv` GHA across all repositories, this avoids having PRs created for each repository at any `uv` version bump @gforcada [#427](https://github.com/plone/meta/issues/427)
- The shared `circular` workflow only fails on dependency cycles the repository takes part in.
  It sets `PIPFORESTER_SELECT` to the repository name, which needs `pipforester` 1.1.0 or later.
  @jensens 


### Bug fixes:

- Add `.venv` to the `.gitignore` file of packages.  @mauritsvanrees 
- Remove Python 3.11 from Plone 6.3 test matrix @gforcada 

## 2.12.0 (2026-10-19)


### New features:

- Add a `plone_mappings` option to the `[pyproject]` section, `true` by default. Set it to `false` to leave the Zope and Plone `dependencychecker` mappings out, for packages used outside the Zope world. @kunalKumar-13 [#173](https://github.com/plone/meta/issues/173)
- Switch to `prek` to run pre-commit hooks @gforcada [#319](https://github.com/plone/meta/issues/319)


### Bug fixes:

- Fix the build cache of the `container-image-build` and `container-image-push` workflows, which was written under the base tag but read under the cache key, so it was never reused. The cache is now written per branch and falls back to the default branch. @sneridagh 
- Update `JarvusInnovations/background-action` GHA version to v2. @sneridagh 
- Update `astral-sh/setup-uv` GHA version @gforcada 

## 2.11.1 (2026-08-15)


### Bug fixes:

- Handle more licenses on `setup-to-pyproject` script @gforcada 
- rfbrowser: only init chromium.  @mauritsvanrees 


### Internal:

- Let Dependabot update the dependencies of our composite actions under `.github/actions`, which the previous `directory: "/"` configuration did not reach @ericof 


### Documentation:

- Document the inputs, secrets and required caller permissions of every shared workflow and composite action, and explain that shell-expanded options inputs are word-split and must not contain quotes @ericof [#404](https://github.com/plone/meta/issues/404)

## 2.11.0 (2026-08-08)


### New features:

- Implement security measures from `zizmor` @gforcada [#384](https://github.com/plone/meta/issues/384)

## 2.10.1 (2026-08-07)


### Bug fixes:

- Ensure any custom specific GHA job exist @gforcada [#356](https://github.com/plone/meta/issues/356)
- Dynamically add `tox.ini` to `check-python-versions`'s argument in its pre-commit hook @gforcada [#379](https://github.com/plone/meta/issues/379)
- Fix entry-points conversion on setup-to-pyproject script @gforcada [#387](https://github.com/plone/meta/issues/387)
- On project's metadata, specify that readme's content type is markdown in case it is @gforcada [#398](https://github.com/plone/meta/issues/398)
- Bump some pre-commit tools' versions @gforcada 
- Update `astral-sh/setup-uv` GHA version @gforcada 


### Internal:

- Use Python 3.14 for plone.meta's own CI jobs @gforcada 

## 2.10.0 (2026-07-09)


### New features:

- Added `zpretty-check-path` and `zpretty-options` inputs to the `backend-lint` reusable workflow, allowing a custom check path and additional command-line options to be passed to `zpretty`. @ericof [#389](https://github.com/plone/meta/issues/389)


### Bug fixes:

- Bump GHA versions @dependabot 
- Bump `astral-sh/setup-uv` GHA version @gforcada 

## 2.9.0 (2026-05-28)


### New features:

- Add Plone 6.3 to the test matrix.
  Test this on Python 3.10-3.14.
  @mauritsvanrees 
- Bumped default Plone version in setup_backend_uv action from 6.1.1 to 6.2.0. @ericof 


### Bug fixes:

- Restore Python 3.9 as one of the default Pythons for Plone 6.0.  @mauritsvanrees 


### Internal:

- Updated shared workflows and actions to use astral-sh/setup-uv@v8.1.0 with built-in caching. @ericof [#364](https://github.com/plone/meta/issues/364)
- Updated setup_frontend action to use actions/setup-node@v6.4.0 with built-in pnpm caching. @ericof 

## 2.8.0 (2026-04-10)


### New features:

- Add `setup-to-pyproject` script to move `setup.py` metadata into `pyproject.toml` @gforcada [#315](https://github.com/plone/meta/issues/315)


### Bug fixes:

- Bump `setup-uv` GHA version @gforcada 

## 2.7.0 (2026-04-10)


### New features:

- Switch GHA workflows used by projects configured with `plone.meta` to `tox-uv` to speed them up @gforcada [#246](https://github.com/plone/meta/issues/246)
- Ensure the `[project]` table is not removed from `pyproject.toml` @gforcada [#315](https://github.com/plone/meta/issues/315)
- Update `z3c.dependencychecker` @gforcada 

## 2.6.0 (2026-03-16)


### Bug fixes:

- Allow maintenance branches to run GHA workflows from `meta.yml` @gforcada [#337](https://github.com/plone/meta/issues/337)
- Add workflow_dispatch trigger for generated test-matrix workflows.  @mauritsvanrees 


### Internal:

- Remove outdated GitHub workflow @gforcada 


### Documentation:

- Add documentation following Diataxis framework @jensens 


### Tests:

- Add test suite and code coverage @jensens @gforcada 

## 2.5.1 (2026-03-09)


### Bug fixes:

- Bump isort version @gforcada 

## 2.5.0 (2026-03-09)


### New features:

- Update `black` and `pyupgrade` to use the lowest python version supported from the test matrix @gforcada [#285](https://github.com/plone/meta/issues/285)
- Detect upper bound for setuptools in build-system.
  For `pkg_resources` namespaces, use `setuptools<82`, otherwise `setuptools<83`.
  @mauritsvanrees 


### Bug fixes:

- Add missing newline on news entry files @gforcada 
- Adjust indentation on gitlab-ci.yml @gforcada 
- Do not add trailing colons on changes subheadings @gforcada 
- GHA: Fix platforms input not being passed to docker/build-push-action. @ericof 

## 2.4.0 (2026-02-27)


### New features:

- Add Python 3.14 to the test matrix of Plone 6.2.  @mauritsvanrees 
- Add option `use_test_matrix`, default true.
  When false, don't use the test matrix. 
- Switch to Debian Trixie, more updates to Python 3.14.

  Use Debian Trixie for all Platforms, remove the 3.9 image reference and add
  more updates Python 3.14 support.
  [thet] 


### Bug fixes:

- Set `constrain_package_deps` to true when not explicitly set, even when using `mxdev`.
  @mauritsvanrees [#316](https://github.com/plone/meta/issues/316)
- Add tox option `skip_test_extra`.
  Packages that don't have the standard `test` extra should set this option.
  Otherwise tests fail latest `tox`.
  @mauritsvanrees [#325](https://github.com/plone/meta/issues/325)

## 2.3.2 (2026-02-11)


### Bug fixes:

- Handle repositories without towncrier, when converting them to native namespace @gforcada [#312](https://github.com/plone/meta/issues/312)
- pin setuptools to version < 82.0.0 in the tox-qa template [testenv:dependencies]
  this fix `ModuleNotFoundError: No module named 'pkg_resources'` if run `tox -e dependencies` in a project
  z3c.dependencychecker is not ready for PEP 420 native namespace @1letter [#320](https://github.com/plone/meta/issues/320)

## 2.3.1 (2025-12-15)


### Bug fixes:

- Remove Python 3.9 from testing matrix as it went EOL @gforcada 
- Update GHA version pins @gforcada 

## 2.3.0 (2025-12-06)


### New features:

- Replace ``pkg_resources`` namespace with PEP 420 native namespace.
  Support only Plone 6.2 and Python 3.10+. [#3928](https://github.com/plone/meta/issues/3928)

## 2.2.2 (2025-11-11)


### Bug fixes:

- `switch-to-pep420` script: remove `setuptools` dependency.  @mauritsvanrees [#3982](https://github.com/plone/meta/issues/3982)

## 2.2.1 (2025-11-08)


### Bug fixes:

- Fix switch to native namespace script to expect `bumpversion` to be globally available @gforcada 

## 2.2.0 (2025-11-08)


### New features:

- Add and adapt switch-to-pep420 script from zope meta. [#3982](https://github.com/plone/meta/issues/3982)
- Setup uv in frontend shared workflows -- used by repoplone. @ericof 
- Support github options `extra_lines` and `extra_lines_after_os_dependencies`. @mauritsvanrees 


### Bug fixes:

- Do not add `test_deps_additional` to `circular` and `release-check` tox envs. @mauritsvanrees [#293](https://github.com/plone/meta/issues/293)

## 2.1.0 (2025-09-12)


### New features:

- Support combinations of multiple versions of Plone and Python in tox. @gforcada [#234](https://github.com/plone/meta/issues/234)
- Add Plone 6.2 on the default test matrix generated by `plone.meta` @gforcada [#255](https://github.com/plone/meta/issues/255)
- Add reusable workflows and composite actions to be used with projects generate via Cookieplone. @ericof [#277](https://github.com/plone/meta/issues/277)
- Test matrix: allow specifying `["*"]` as Python list.
  We replace it with the default Python versions list supported on the given Plone version.
  @mauritsvanrees 


### Bug fixes:

- Handle custom `test_matrix` with only a single Python version @gforcada [#260](https://github.com/plone/meta/issues/260)
- Restrict `setuptools` to less than 80 when building a package.
  Require `wheel` as well in the `build-system`.
  See also [pep 517](https://peps.python.org/pep-0517/) and [pep 518](https://peps.python.org/pep-0518/).
  [maurits] [#267](https://github.com/plone/meta/issues/267)
- Fix testing with PyPy in the testing matrix. 


### Documentation:

- Add an upgrade guide. @gforcada [#234](https://github.com/plone/meta/issues/234)
- Document the new composite actions and reusable workflows. @ericof [#277](https://github.com/plone/meta/issues/277)

## 2.0.0 (2025-02-11)


### New features

- Allow to configure extra options on `i18ndude`'s `pre-commit` configuration @Akshat2Jain [#133](https://github.com/plone/meta/issues/133)
- Install browsers (for playwright) on packages that run
  plone.app.robotframework tests @gforcada [#155](https://github.com/plone/meta/issues/155)
- Allow setting GHA environment variables @ericof [#164](https://github.com/plone/meta/issues/164)
- Implement conditional towncrier configuration depending on
  existing `news/` folder @petschki [#170](https://github.com/plone/meta/issues/170)
- Allow customizing enabled gitlab-ci jobs @petschki [#171](https://github.com/plone/meta/issues/171)
- In generated `pyproject.toml` files, add `build-system` requiring `setuptools` 68.2+.
  Also, build the package in isolation, so the build is free to use the required `setuptools` version.
  This combination fixes possible `ModuleNotFoundErrors` for `plone.app.*` packages @mauritsvanrees [#172](https://github.com/plone/meta/issues/172)
- Ignore `.*project` in git @wesleybl [#179](https://github.com/plone/meta/issues/179)
- `tox`: allow to configure what gets in `testenv` environment @gforcada [#185](https://github.com/plone/meta/issues/185)
- Configure `dependabot` to get GHA updates. @gforcada [#201](https://github.com/plone/meta/issues/201)
- GHA: Allow to run `tox -e test` with multiple python versions @gforcada [#210](https://github.com/plone/meta/issues/210)
- Made `pytest-plone` test dependency in `tox.ini` optional. Specify `use_pytest_plone =
  false` if you don't want to use it.
  Also added `check_manifest_extra_lines` for `pyproject.toml`, you can use it for
  specifying corner cases like `ignore-bad-ideas` @reinout [#212](https://github.com/plone/meta/issues/212)
- Use tomlkit for TOML read/write operations
  it allow custom regexes with backslahes in meta.toml
  it is a port of https://github.com/zopefoundation/meta/pull/215 [#229](https://github.com/plone/meta/issues/229)
- Turn this repository into a proper Python distribution. @gforcada [#239](https://github.com/plone/meta/issues/239)
- Make `plone.meta` an actual python distribution releasable in PyPI @gforcada [#248](https://github.com/plone/meta/issues/248)
- When creating a branch, use the git commit hash from meta repository @gforcada 


### Bug fixes

- Only run a GHA on Linux, while we wait for a counterpart for Windows @gforcada [#180](https://github.com/plone/meta/issues/180)
- Moved inline comments in .editorconfig to their own lines: the spec at
  https://spec.editorconfig.org/#no-inline-comments forbids it @reinout [#208](https://github.com/plone/meta/issues/208)
- Stop relying on GitHub repository/organization variables @gforcada [#210](https://github.com/plone/meta/issues/210)
- Preventing lines with only spaces in the generated tox.ini @reinout [#212](https://github.com/plone/meta/issues/212)
- On `.meta.toml` file installed by `plone.meta`, write `plone.meta`'s version on `commit-id` rather than a commit.
  We are no longer running `plone.meta` out of a checkout, but rather from a release version @gforcada [#248](https://github.com/plone/meta/issues/248)
- Fix `dependabot.yml` location @gforcada [#252](https://github.com/plone/meta/issues/252)
- Do not track packages on `packages.txt` by default @gforcada 
- Ensure that `prettier`'s default line length is respected @gforcada 
- Mark old `shared-workflows` GHA as deprecated @gforcada 


### Internal

- Add .gitignore @wesleybl [#178](https://github.com/plone/meta/issues/178)
- Editorconfig: Restructure the frontend config.

  - Add an xml type to the xml section.
  - Move the HTML type to the xml section.

  This allows more easily for frontend related files except HTML files to be
  reconfigured for an 4-space indentation. 4 spaces for JS/CSS related code is
  the default style in Patternslib/Mockup. style @thet [#197](https://github.com/plone/meta/issues/197)


### Documentation

- Add a note on how to disable i18ndude checks.
  Add a note on how to apply a customized configuration.
  @thet [#200](https://github.com/plone/meta/issues/200)

## 1.0.0 (2023-07-12)


### New features:

- Allow passing arguments to `tox -e test`.
  [@mauritsvanrees] #0
- Run robot tests as well (pass `--all` to `zope.testrunner`)
  [@mauritsvanrees] #0
- Generate XML coverage reports.
  [@gforcada] #0
- Handle repositories that do not have `towncrier` configured.
  [@petschki] #0
- Add `skip` option to `codespell`.
  [@petschki] #0
- Fix deletion of old files.
  [@mauritsvanrees] #0
- Use `pre-commit` to manage most of QA/linting tools.
  [@mauritsvanrees] #0
- Make `tox` fail if the environment is not defined.
  [@mauritsvanrees] #0
- Allow to install extra dependencies on tox environments.
  [@gforcada] #0
- Allow updating the current branch, rather than creating a new one.
  [@mauritsvanrees] #0
- Update `pre-commit` configuration.
  [@ale-rt] #0
- Allow repositories to not be recorded in `packages.txt`.
  [@gforcada] #0
- Report branch coverage.
  [@gforcada] #0
- Major update on the documentation.
  [@gforcada] #0
- Decide on standard towncrier snippets.
  [@gforcada] #2
- Do not push repository changes by default.
  [@gforcada] #3
- Do not run `tox` in parallel mode,
  when first configuring a repository.
  [@gforcada] #4
- New linting tool: check-manifest.
  [@gforcada] #6
- Use `git ls-files` to get the files that need to be linted.
  [@gforcada] #11
- Display project dependencies in a visual graph.
  [@gforcada] #14
- Run distributions' tests.
  [@gforcada] #15
- Add automatic (towncrier) news entry when configuring a repository.
  [@gforcada] #20
- Keep `setup.metadata` and `setup.options` in .meta.toml.
  [@mauritsvanrees] #24
- Add another linter: pyroma.
  [@gforcada] #28
- Analyze package dependencies with `z3c.dependencychecker`.
  [@gforcada] #34
- New formatter: zpretty.
  [@gforcada] #35
- New linter: `pipforester` (find circular dependencies).
  [@gforcada] #42
- New linter: check-python-versions
  [@gforcada] #44
- Generate coverage reports.
  [@gforcada] #45
- Support markdown for towncrier news snippets.
  [@gforcada] #49
- Add default dependency mappings for `z3c.dependencychecker`.
  [@gforcada] #52
- New linter: i18ndude.
  [@gforcada] #60
- Manage `.gitignore` as well.
  [@gforcada] #62
- Allow to configure OS dependencies to be installed (for CI jobs).
  [@gforcada] #65
- Allow to specify extra configuration options for `flake8`,
  like exclude files, plugins, etc..
  [@gforcada] #71
- Show coverage reports on GHA job summaries.
  [@gforcada] #72
- Improve documentation of all options, and ensure all options are documented.
  [@gforcada] #82
- Do not rely on a centralized workflow, but rather install shim GHA workflows.
  [@gforcada] #87
- New linter: `twine` to ensure repositories are always ready to be released.
  [@gforcada] #98
- Automatically detect if `pytest` or `zope.testrunner` is used.
  [@ericof] #120
- Add support for GitLab CI.
  [@gforcada] #131
- Allow to extend all sections of `pyproject.toml`.
  [@gforcada] #135
- Allow to specify a custom constraints.txt for `tox` environments to use.
  [@gforcada] #136
- Allow to specify environment variables on `tox.ini`.
  [@gforcada] #143
- Allow to specify towncrier issue format.
  [@ericof] #147
- Allow to customize GHA shim.
  [@ericof] #150
- Add `mxdev` support.
  [@ericof] #151


### Bug fixes:

- Do not ignore `setuptools` on `plone.base` mapping.
  [@mauritsvanrees] #0
- Use `constrain_package_deps = true` on `tox.ini`.
  [@mauritsvanrees] #0
- Fix changelog template to have a leading dot.
  [@mauritsvanrees] #0
- Add `ExtensionClass` namespaces on `Zope` mapping.
  [@jensens] #0
- Update `.gitignore` defaults.
  [@petschki] #0, #111
- Ignore `tox.ini` from check-manifest.
  [@gforcada] #5
- Adjust `flake8` configuration to be compatible with `black`.
  [@mauritsvanrees] #23
- Allow to configure `codespell` to ignore some words.
  [@gforcada] #29
- Specify, on `pyupgrade`, which python version to lint.
  [@mauritsvanrees] #41
- Add a missing `codespell` dependency.
  [@gforcada] #47
- Move `check-manifest` configuration over to `pyproject.toml`.
  [@gforcada] #56
- Improve codespell default configuration options by providing sane defaults.
  [@gforcada] #57
- Enforce `pipforester` to be run always.
  [@gforcada] #77
- Do not install dependencies on `z3c.dependencychecker` tox environment.
  [@gforcada] #84
- Ignore coverage errors when generating reports.
  [@mauritsvanrees] #110
- Update `.editorconfig` defaults.
  [@ericof] #116
- Update `.gitignore` defaults.
  [@ericof] #123
