// Compile/link-only probe. This image must never be launched.
// No generated product manifest, publisher identity, or trust-policy substitute.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <windows.h>
#include <delayimp.h>

static_assert(sizeof(void*) == 8, "Windows x64 target required");
static_assert(PY_MAJOR_VERSION == 3 && PY_MINOR_VERSION == 12,
              "CPython 3.12 headers required");
static_assert(PY_MICRO_VERSION == 10, "Pinned CPython 3.12.10 supply required");
#if defined(_DEBUG) || !defined(_MT) || defined(_DLL)
#error Release static host CRT (/MT) required
#endif

int main() {
    PyConfig config;
    PyConfig_InitIsolatedConfig(&config);
    PyStatus status = Py_InitializeFromConfig(&config);
    PyConfig_Clear(&config);
    return PyStatus_Exception(status) ? 1 : 0;
}
