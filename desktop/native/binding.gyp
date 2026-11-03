{
  'targets': [
    {
      'target_name': 'qa_b_startup_peer',
      'sources': ['b_startup_peer_win.cc'],
      'include_dirs': ['../bootstrap/generated'],
      'defines': ['NAPI_VERSION=8', 'UNICODE', '_UNICODE', 'WIN32_LEAN_AND_MEAN', 'NOMINMAX', '_WIN32_WINNT=0x0A00'],
      'conditions': [
        ['OS=="win"', {
          'libraries': ['bcrypt.lib', 'crypt32.lib', 'wintrust.lib'],
          'msvs_settings': {
            'VCCLCompilerTool': {
              'AdditionalOptions': ['/std:c++17', '/EHsc', '/guard:cf'],
              'ExceptionHandling': 1,
              'RuntimeTypeInfo': 'false',
              'WarningLevel': 4
            },
            'VCLinkerTool': {
              'AdditionalOptions': ['/guard:cf', '/DYNAMICBASE', '/NXCOMPAT']
            }
          }
        }, {
          'type': 'none',
          'sources': []
        }]
      ]
    }
  ]
}
