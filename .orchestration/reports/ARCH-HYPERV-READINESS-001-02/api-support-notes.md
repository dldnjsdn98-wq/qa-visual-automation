# Local read support — advisory evidence

2026-10-03. Galileo01a10210-57c4-7b12-941c-5583956e12e6, high/gpt-6.1-sol/high requested, actual unverified. Read-only sidecar, completed and closed; no files or host queries. Parent02 integrates conclusions; this is not independent08 acceptance.

Fresh official browser reads reported by Galileo:

- https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/get-service?view=powershell-5.1
- https://learn.microsoft.com/en-us/powershell/module/cimcmdlets/get-cimclass?view=powershell-5.1
- https://learn.microsoft.com/en-us/powershell/module/cimcmdlets/get-ciminstance?view=powershell-5.1
- https://learn.microsoft.com/en-us/windows/win32/hyperv_v2/msvm-virtualsystemmanagementservice
- https://learn.microsoft.com/en-us/windows/win32/wmisdk/user-account-control-and-wmi
- https://learn.microsoft.com/en-us/windows/win32/wmisdk/access-to-wmi-namespaces
- https://learn.microsoft.com/en-us/windows/win32/services/service-security-and-access-rights

These are attributed sidecar retrievals, not parent browser fetches or local installation proof. Temporary browser tab closed. An additional search encountered a challenge after timeout, not retried; unrelated inaccessible repository directories were not retried. Prior Q0 API notes were reused only as attributed history.

## Bindings and limits

The exact three signatures are data in `read-signatures.txt`, ordered service, class schema, filtered service instance. `Get-Service` defaults local and returns ServiceController; its documentation does not specify every internal SCM call. Status is the service lane's observation, not registry Start or service-class health constants. Local status query access requires SERVICE_QUERY_STATUS; actual vmms DACL/token access remains unverified.

Omitting ComputerName/CimSession/InputObject on the two CIM reads uses local COM/WMI. Even ComputerName localhost would create a WSMan temporary session and is forbidden. No remote credentials, explicit session creation, associations or methods. OperationTimeoutSec is omitted: default0 delegates to server timeout, not a30s cancellation mechanism. Shallow excludes subclasses; Filter selects Name='vmms'; this is a management-service-instance query, not VM enumeration or an exact object-path Get.

Name is a string key documented as vmms. Property Name also causes all key properties to be returned: InstanceID, CreationClassName, SystemCreationClassName and SystemName. Select only Name for publication; do not serialize keys/objects wholesale or promote SystemName to approved host identity. Other unselected properties can be unpopulated, not evidence of feature absence. Get-CimClass PropertyName would filter class selection, not project properties; it is not used.

The management-service class's Started=True, EnabledState=2, HealthState=5 and OperationalStatus=2 are documented constants. Status is unused and StartMode is null. Do not use them as actual service state, health or startup configuration. Minimum API platform is Windows8 desktop applications / Windows Server2012 desktop applications; namespace Root/Virtualization/V2, MOF WindowsVirtualization.V2.mof, implementation Vmms.exe. This establishes documented API support minima only, not present-host edition, lifecycle eligibility, functional virtualization or guest isolation. Cmdlet syntax uses Windows PowerShell5.1 docs; installed runtime/modules have not been probed.

WMI namespace security evaluates caller token; WBEM_ENABLE allows instance reads, with provider security/impersonation and UAC filtering additional factors. No universal minimum group/elevation entitlement is established here. Existing token only; denial does not mean absence and must stop without ACL/group/security changes.

Successful schema retrieval proves accessible registration of that exact management API; a successful filtered instance read proves that exact local read worked then. Neither proves the complete Hyper-V feature installation. Missing namespace/class describes only that endpoint. Empty instance, denied access, provider error or timeout leaves availability UNKNOWN. No Hyper-V PowerShell module loading or feature/hardware/OS queries are needed. COM/WMI may induce incidental provider activity, auditing and allocation; no zero-activity or lifetime guarantee is claimed.

All commands remain NOT_RUN; source review alone never promotes installed support/access to OBSERVED.
