# Release Notes

The following contains all major, minor, and patch version release notes.

> 🆕 New Items Support   |   ✨ New Functionality   |   🔧 Bug Fix   |   ⚡ Additional Optimizations   |   📝 Documentation Update


## [v0.2.0](https://pypi.org/project/ms-fabric-cli/0.2.0/)

*Release date: 2025-04-24*

> ⚠️ Breaking Change: Python v3.13+ is not yet supported.  

* 🆕 Support [VariableLibrary](https://learn.microsoft.com/en-us/fabric/cicd/variable-library/variable-library-overview) and [CopyJob](https://learn.microsoft.com/en-us/fabric/data-factory/what-is-copy-job)
* ✨ Support Service Principal authentication with Federated credentials
* ✨ Support `~/` as a valid path in input and output parameters in `import` and `export` commands 
* 🔧 Fix connection-creation issue in On-Premises Gateways (Standard & Personal)
* 🔧 Fix whitespace issue in `cp` and `mv` commands with local paths
* 🔧 Fix copy OneLake to OneLake with encoded data
* 🔧 Fix user login with `--tenant` parameter
* ⚡ Enhance auth error messages
* ⚡ Limit the number and size of log files
* 📝 Update [docs](https://microsoft.github.io/fabric-cli/) with the python supported versions

## [v0.1.10](https://pypi.org/project/ms-fabric-cli/0.1.10/)

*Release date: 2025-03-27*

* ✨ Support item overwrite in `cp` and `mv`
* 🔧 Fix binary output in `export` (e.g. report images)
* 🔧 Fix shortcut creation when exists for `ln`
* 📝 Enhance settings descriptions

## [v0.1.9](https://pypi.org/project/ms-fabric-cli/0.1.9/)

*Release date: 2025-03-25*

* ✨ Initial public release
* ✨ Released to PyPi
* ✨ Onboarded to Github Pages
