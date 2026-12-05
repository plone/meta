Add an `auto-update.yml` workflow that runs `config-package` every Saturday from the latest plone.meta release and opens a pull request with the changes.
With it, pre-commit.ci updates quarterly and Dependabot monthly.
Disable it with `auto_config_package = false` in the `[github]` section of `.meta.toml`.
@jladage
