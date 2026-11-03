// Diagnostic declarations only; never a production manifest.
#pragma once
#if !defined(QA_B_COMPILE_ONLY) || QA_B_COMPILE_ONLY != 1
#error Diagnostic_contract_requires_QA_B_COMPILE_ONLY_1
#endif
#include <cstdint>
namespace qa_b_compile_only {
struct File {const char* path; const char* sha256; std::uint64_t length; const char* publisher_sha256;};
struct Extension {const char* module; const char* path;};
struct DirectoryEntry {const char* directory; const char* name;};
extern const bool policy_configured;
extern const bool provisioning_authorized;
extern const bool namespace_qualified;
extern const unsigned bootstrap_version;
extern const std::uint64_t namespace_os_build;
extern const std::uint64_t namespace_filesystem_flags;
extern const std::uint64_t namespace_volume_serial;
extern const char archive_sha256[];
extern const char policy_sha256[];
extern const char manifest_sha256[];
extern const char python_dll[];
extern const char python_version[];
extern const char python_home[];
extern const char stdlib_zip[];
extern const char host_filename[];
extern const char root_suffix[];
extern const char seed_target[];
extern const char seed_bundle_relative[];
extern const char namespace_recipe_sha256[];
extern const char namespace_ntdll_sha256[];
// Synthetic type-probe extent1; no element values or real counts.
extern const char* const host_publishers[1];
extern const File files[1];
extern const Extension extensions[1];
extern const char* const dll_directories[1];
extern const DirectoryEntry directory_entries[1];
}
