# UI for VMware Salt for VCF Components

VCF Salt UI is a browser client for the Salt RaaS API in VMware Cloud Foundation (VCF) 9.1.1 and later, also referred to as [VMware Salt for VCF Components](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/vcf-salt-raas-programming-guide.html). Use it to inspect minions, run Salt jobs and commands, and build configuration assessments and remediations. VCF provides authentication, the Salt fileserver, and job execution.

![](screenshots/screenshot-1.png)

## Quick start

1. Generate a **vIDB Salt RaaS API token** for your VCF environment by following Broadcom's programming guide. [Preparing to Use the Salt RaaS APIs](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/vcf-salt-raas-programming-guide/preparing-to-use-the-salt-raas-apis.html)
2. From the repository directory, start the local server with Python 3. There are no frontend build steps or package dependencies.

   ```sh
   python3 salt-ui-proxy.py
   ```
3. Open [http://localhost:8080/](http://localhost:8080/). Under **Connection**, choose **Add a connection** and enter your vIDB and Salt RaaS hostnames. You can save the endpoint pair for later use.
4. Paste the vIDB Salt RaaS API token and select **Connect**. The app exchanges it for a bearer JWT.

Use `--port 9000` if port 8080 is in use. Bare hostnames use `/acs/t/CUSTOMER/token` on vIDB and `/raas/rpc` on RaaS. Enter the full endpoint URL to use a different port or path.

The bundled proxy binds to loopback and disables upstream TLS certificate verification. Use it locally. The browser stores the login session in local storage. **Disconnect** clears the session and keeps saved endpoint pairs.

## Features

- **Dashboard, Minions, and Targets** show recent activity, minion details, and saved groups.
- **Jobs** manages saved jobs and displays per-minion output beneath the job list. **Run Command** handles ad-hoc commands. **Activity** and **Scheduling** show past runs and manage scheduled jobs.
- **Generator** combines controls from multiple components into one Jinja file and a matching SLS. It provides typed value editors and can create saved assessment or remediation jobs. Assessments use `test=true` to report drift.
- **Files** manages SLS and Jinja files by Salt environment.
- **API Console** starts with the required parameters, offers examples on demand, and previews requests as curl or raw HTTP.

## Control coverage

The app includes **306 component-control entries**, of which **298** have a matching published schema. Its catalog starts with the **304** entries in the 9.1.1 upstream generator and adds two License Server entries. Broadcom's public catalog lists **329** entries across VCF 9.1.0, 9.1.1, and 9.1.2. These counts are by component and control ID. ESX and VM controls run through the vCenter minion, and NSX Edge controls through the NSX Manager minion. **Manual target** indicates that Salt UI has no built-in minion-kind mapping for that component.

| Component | Target minion kind | Salt UI | Schema-backed | Broadcom catalog |
| --- | --- | ---: | ---: | ---: |
| vCenter | `vcenter` | 72 | 72 | 75 |
| ESX hosts | `vcenter` | 74 | 74 | 74 |
| Virtual machines | `vcenter` | 20 | 19 | 20 |
| SDDC Manager | `sddcm` | 11 | 10 | 17 |
| VCF Operations | `ops` | 16 | 16 | 16 |
| NSX Manager | `nsxm` | 31 | 31 | 31 |
| NSX Edge | `nsxm` | 9 | 9 | 9 |
| Cloud Proxy | `cloud-proxy` | 11 | 11 | 11 |
| VCFMS (VMSP) | `vmsp` | 4 | 3 | 10 |
| License Server | `ls` | 2 | 1 | 4 |
| AVI | Manual target | 10 | 10 | 10 |
| HCX | Manual target | 21 | 20 | 21 |
| Operations for Networks | Manual target | 12 | 12 | 12 |
| Orchestrator | Manual target | 7 | 7 | 7 |
| VCF Automation | Manual target | 6 | 3 | 12 |
| **Total** | | **306** | **298** | **329** |

Check the catalog's **Release** column for compatibility with a particular VCF installation. Live compatibility depends on the installed VCF version and modules.

## Contributing

The frontend is written in vanilla JavaScript and lives in [vcf-salt-ui.html](vcf-salt-ui.html). The local server and API proxy use Python's standard library. See [AGENTS.md](AGENTS.md) for implementation notes and contributor checks.

## References

- [VMware Salt for VCF Components API](https://developer.broadcom.com/xapis/vmware-salt-for-vcf-components-api/latest/)
- [VCF configuration IDs, schemas, and releases](https://developer.broadcom.com/xapis/vmware-salt-for-vcf-components-api/latest/vcf_config_ids.html)
- [Upstream Salt for VCF 9.1.1 generator](https://saltstack.github.io/salt-for-vcf/SaltforVCF-StateandJinjaFile-Generator-911.html)
