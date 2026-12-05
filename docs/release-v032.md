# TRIPOL 0.32

Windows and Linux x86-64. Eight expanded native libraries: FILES (80), PROCESS (47), SYSTEM (27), CRYPTO (32), REGEX (23), JSON (57), NETWORK (50), WEB (99): 415 entries, 442 signature variants.

The 0.32 native package stages these libraries into its default stdlib. The compatibility/browser catalog remains separate. Programs using native transport, system services, cryptography or regex may require the bundled launcher and platform libraries. See [the library guide](standard-library-v032.md) and [installation](native-distribution.md).

Windows Setup is unsigned. Verify SHA256SUMS.txt; the official signed update feed is not active. This is pre-1.0 software. Existing documented limitations remain applicable; passing CI is not an independent security audit.
