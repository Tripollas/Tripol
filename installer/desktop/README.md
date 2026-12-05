# TRIPOL Setup

Offline Windows x64 Setup for the TRIPOL 0.33.0 native distribution. Previous installers remain available from their respective releases.

## Design

The dark monochrome interface uses a Liquid Glass-inspired material adapted to WPF: layered translucency and restrained reflection for the navigation and action controls, an opaque reading surface, rounded controls, Pol, bilingual text, visible keyboard focus and a high-contrast fallback. Transitions are disabled when Windows disables client-area animation. This is not Apple's native Liquid Glass renderer; there is no expensive real-time optical refraction. The UI uses Windows PowerShell 5.1 and the WPF framework supplied with normal Windows 10/11 desktop installations. No browser or Electron is required.

Design reference: [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), specifically the Liquid Glass style record, WPF guidance and accessibility/interaction rules. The source guidance was consulted directly; its local search CLI was not run.

## Build and validate

Compiler CI on main builds the strictly bootstrapped native `tripc.exe`, packages the 56 libraries and the native launcher and DLLs, and embeds the offline bundle and optional editor into the Setup executable. Generated bundle.zip and pol.png are build inputs, not source files. The package records SHA-256 for every file and the setup validates those hashes before writing. ZIP extraction uses the Windows .NET Framework API directly, validates each destination and rejects duplicate entries; Windows PowerShell 5.1 runs with its own inbox module path. The artifact is unsigned: verify its checksum against SHA256SUMS.txt in the official release (or the matching trusted Actions run for a CI build). A portable archive is also produced.

Run the executable to open the bilingual wizard. Command line options:
- --quiet --dir "C:\Users\User\AppData\Local\Programs\TRIPOL"
- --quiet --repair --dir "..." --no-path
- --quiet --uninstall --dir "..."
- --no-examples, --no-path, --vscode (optional bundled VSIX)
- --validate-ui --preview-dir "C:\path\captures" (validate WPF and save welcome-page captures)
- --log "C:\\path\\setup.log" (capture diagnostic output for unattended tests)

The installer records owned files, avoids overwriting unmanaged compiler files, preserves modified examples and user files, restores tracked compiler files in Repair mode, and rolls back its changes on handled errors. It compiles and runs a smoke program before reporting success. The existing tripol.exe from older releases is deliberately not removed automatically. Reopen your terminal after changing user PATH.

Known limits: no Windows Apps & Features registration, no automatic network update service, no Authenticode signature, no crash/power-loss transaction recovery. The optional VS Code installation is best effort and is not rolled back with the compiler. CI captures the WPF layout from the actual controls at three sizes. Interactive testing of display scaling and taskbar placement on Windows 10 and 11 is still required.

## Interface polish

The window uses custom Windows chrome, official TRIPOL logo and embedded executable icon. Language selector, radio buttons, checkboxes, text fields, scrollbars and progress bar use monochrome WPF templates. Step navigation scrolls to the top on actual step changes. Short entry, hover and measured progress transitions respect Windows reduced-motion and high-contrast settings. The build uses a pinned rsrc tool to embed the icon; it is not needed on the installed machine. Native WPF rendering is required for visual review.

The Setup artifact and its offline bundle include the Go license from the exact toolchain that built the launcher. The native TRIPOL compiler and standard library are covered by the included Apache 2.0 license.

## Layout refinements

Hover feedback animates opacity without enlarging control bounds. Focus keeps the border thickness stable. The maximized window accounts for native monitor work-area overlap in device-independent pixels, retaining its bottom navigation above the taskbar. The content uses a bounded reading column and a subtle monochrome logo watermark, hidden in high contrast. The welcome screen previews a simple source file and explains the bundled native compiler and offline library. Layout checks cover three window sizes and simulated DPI-scaled insets; real multi-monitor and taskbar placement still require interactive testing.

The wizard opens in English by default; Spanish remains selectable. Decorative watermark markup uses only properties supported by Windows PowerShell 5.1 WPF.

Decorative artwork is placed on a non-measuring Canvas. The sidebar can scroll independently at reduced heights. Headless layout validation arranges the actual root grid with explicit client-area constraints, including simulated maximized DPI insets, and checks each navigation button against the available area.

## Adaptive welcome and Windows identity

The main panel no longer uses a fixed 760-DIP content cap. Its margins, typography and code sample respond to viewport width without scaling hit targets. The original 320-DIP watermark remains fixed at the bottom-right, with 3.5% opacity. Syntax colors match the official documentation and Playground (`#D3B4F0` keyword, `#B9D99E` string), reverting to system colors in high contrast. The redundant welcome paragraph was removed. The WPF host declares a dedicated AppUserModelID and window shell relaunch metadata pointing to the branded launcher executable; this targets taskbar grouping and icons, not renaming the underlying PowerShell process in Task Manager. Windows may retain previously pinned icons until they are unpinned.

## Wizard completion diagnostics

The interactive wizard starts and retains its own .NET worker process, drains both output streams asynchronously, waits for its real exit code and reports that code in the result log. The encoded PowerShell command explicitly propagates the quiet setup exit code. First-use PowerShell progress is suppressed; a well-formed progress-only CLIXML stream is omitted from the displayed log, while genuine errors and mixed streams are preserved. CI's `--validate-ui` now exercises the same worker and completion handler for a real install, an expected repair failure and uninstall in an isolated directory without changing user PATH. Interactive desktop testing remains necessary.
