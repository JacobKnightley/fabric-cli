
# Fabric CLI (Preview)

<br/>

> **Quick links:** [Cheatsheet](./cheatsheet.md) | [Examples](./examples.md) | [Flags](./flags.md) | [Environment](./environment.md) | [Release Notes](./release-notes.md)

<br/>


The Fabric CLI (`fab`) is a fast, file‑system‑inspired command‑line interface for Microsoft Fabric.  
Explore, automate, and script your Fabric environment—right from your terminal.

### Key features

- **File‑system navigation** – `ls`, `cd`, `mkdir`, `cp`, `rm`, `run`
- **Interactive & scripting modes** – switch fluidly between live shell and one‑off commands
- **Automation ready** – ideal for GitHub Actions, Azure Pipelines, or any Bash/PowerShell/Python workflow
- **Cross‑platform** – Windows Terminal, macOS Terminal, Linux shells
- **Built on public APIs** – Fabric REST, OneLake, and Microsoft.Fabric ARM endpoints

<br/>


## 🚀 Install

> **Prerequisite:** Make sure Python version 3.10, 3.11, or 3.12 is installed on your machine and that `python` is accessible from your terminal (`PATH` environment variable).

```bash
pip install ms-fabric-cli
```

The command installs the latest preview version of `fab` on Windows, macOS, and Linux.
If you’re upgrading from an earlier preview, simply run the same command with `‑‑upgrade`.

*Need a different method?* See the [release notes](./release-notes.md) for standalone binaries and package managers as they become available.

<br/>


## 🔐 Authenticate

`fab` supports **interactive, service‑principal, and managed‑identity** sign‑in.  

| **Identity Type**        | **Scenario**                       | **Command**                                                                                    |
|----------------------|------------------------------------|------------------------------------------------------------------------------------------------|
| **User**             | Interactive browser login          | `fab auth login`. (then select *Interactive with a web browser*)                                                                               |
| **Service Principal**| Secret                             | `fab auth login [-u <client_id>] [-p <client_secret>] [--tenant <tenant_id>]`                        |
|                      | Certificate              | `fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem\|p12\|pfx]>] [--tenant <tenant_id>]` |
|                      | Certificate + password   | `fab auth login [-u <client_id>] [--certificate </path/to/certificate.[pem\|p12\|pfx]>] [-p <certificate_secret>] [--tenant <tenant_id>]` |
|                      | Federated token          | `fab auth login [-u <client_id>] [--federated-token <token>] [--tenant <tenant_id>]` |
| **Managed Identity** | System‑assigned                    | `fab auth login --identity`                                                                    |
|                      | User‑assigned                      | `fab auth login --identity [-u <client_id>]`                                                     |

> **Note:** Business‑to‑business (B2B) authentication is not yet supported.  
> More details and scripts: [Auth examples](./examples/auth_examples.md)


<br/>


## 🏁 Run Your First Command

Once you’re signed in, you’re one command away from exploring Fabric.

```bash
fab ls           # list workspaces and items
```

### Switch to interactive mode (optional)

```bash
fab config set mode interactive
fab auth login   # re‑enter with your last auth method
```

You’ll drop into a live shell:

```
Welcome to the Fabric CLI ⚡  Type 'help' for help.
fab:/$ ls
```

> **Encrypted cache error?**  
> If you see `[AuthenticationFailed] Encrypted cache error` on first launch, run:  
> `fab config set encryption_fallback_enabled true` and retry.

From here you can run any command—the full list is in the [Cheatsheet](./cheatsheet.md) and deeper scenarios are in [Usage examples](./examples.md).


<br/>


## 📚 Docs & References

- **[Cheatsheet](./cheatsheet.md)** – single‑page reference for every command  
- **[Usage Examples](./examples.md)** – end‑to‑end scripts and common scenarios  
- **[Flags](./flags.md)** – global and command‑specific options  
- **[Exit Codes](./exit-codes.md)** – status values for CI/CD pipelines  
- **[Environment & Settings](./environment.md)** – configuration keys and env vars  
- **[Release Notes](./release-notes.md)** – latest features, fixes, and breaking changes

<br/>



## ⚙️ What we're currently working on

* **Expand coverage** as new Fabric APIs and item types ship  
* **Improve developer experience** – autocomplete, richer help, better output formatting...  
* **Open source** – making the fabric-cli repo public is part of our roadmap, with plans to enable community contributions and extensions

<br/>



## 💬 Feedback & Support

**Have thoughts on the preview?** We review every submission and your input directly shapes the Fabric CLI roadmap.

- **Submit preview feedback**  
  Use our short [Microsoft Form](https://forms.office.com/r/uhL6b6tNsi) to report issues, request enhancements, or ask questions.

- **Stay in the loop**  
  Join the conversation in [r/MicrosoftFabric on Reddit](https://www.reddit.com/r/MicrosoftFabric/) — follow updates, share tips, and connect with other CLI users.

- **Share feature ideas**  
  Post and vote on suggestions in the [Fabric Ideas Portal](https://ideas.fabric.microsoft.com/).

- **Get community help**  
  Ask technical questions in the [Developer Community Forum](https://community.fabric.microsoft.com/t5/Developer/bd-p/Developer) — the Fabric team and community experts are ready to help.

- **Need enterprise assistance?**  
  Reach out to your Microsoft account manager or open a ticket with the [Fabric Support Team](https://support.fabric.microsoft.com/).

*Thank you for helping us build the best CLI experience possible!*



