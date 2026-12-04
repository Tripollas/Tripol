//go:build windows && desktopsetup

package main

import (
	"embed"
	"flag"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
)

//go:embed bundle.zip setup.ps1 setup.xaml pol.png logo.png
var resources embed.FS

func run() error {
	quiet := flag.Bool("quiet", false, "install without opening the wizard")
	repair := flag.Bool("repair", false, "repair a managed installation")
	uninstall := flag.Bool("uninstall", false, "remove managed installation files")
	destination := flag.String("dir", "", "installation directory")
	noPath := flag.Bool("no-path", false, "do not add to user PATH")
	noExamples := flag.Bool("no-examples", false, "skip examples and documentation")
	editor := flag.Bool("vscode", false, "install the bundled VS Code extension, if available")
	validate := flag.Bool("validate-ui", false, "validate the WPF interface without showing it")
	preview := flag.String("preview-dir", "", "write WPF layout captures when validating")
	cancel := flag.String("cancel-file", "", "request cancellation by creating this file during quiet setup")
	logPath := flag.String("log", "", "write installation diagnostic output to this file")
	flag.Parse()
	if flag.NArg() != 0 || (*repair && *uninstall) {
		return fmt.Errorf("invalid setup arguments")
	}
	temp, err := os.MkdirTemp("", "tripol-setup-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(temp)
	for _, name := range []string{"bundle.zip", "setup.ps1", "setup.xaml", "pol.png", "logo.png"} {
		data, err := resources.ReadFile(name)
		if err != nil {
			return err
		}
		// Windows PowerShell 5.1 requires a BOM for UTF-8 script source.
		if name == "setup.ps1" {
			data = append([]byte{0xef, 0xbb, 0xbf}, data...)
		}
		if err := os.WriteFile(filepath.Join(temp, name), data, 0600); err != nil {
			return err
		}
	}
	root := os.Getenv("SystemRoot")
	if root == "" {
		return fmt.Errorf("SystemRoot is not defined")
	}
	ps := filepath.Join(root, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
	args := []string{"-NoLogo", "-NoProfile", "-NonInteractive", "-STA", "-ExecutionPolicy", "Bypass", "-File", filepath.Join(temp, "setup.ps1")}
	if *destination != "" {
		args = append(args, "-Destination", *destination)
	}
	if *quiet {
		args = append(args, "-Quiet")
	}
	if *repair {
		args = append(args, "-Action", "Repair")
	}
	if *uninstall {
		args = append(args, "-Action", "Uninstall")
	}
	if *noPath {
		args = append(args, "-NoPath")
	}
	if *noExamples {
		args = append(args, "-NoExamples")
	}
	if *editor {
		args = append(args, "-Editor")
	}
	if *validate {
		args = append(args, "-ValidateUI")
	}
	if *preview != "" {
		args = append(args, "-PreviewDir", *preview)
	}
	if *cancel != "" {
		args = append(args, "-CancelFile", *cancel)
	}
	cmd := exec.Command(ps, args...)
	// PS7 runners can inject their module directories into Windows PowerShell
	// 5.1. Restrict this installer to the inbox 5.1 modules.
	executable, err := os.Executable()
	if err != nil {
		return err
	}
	cmd.Env = append(os.Environ(), "PSModulePath="+filepath.Join(filepath.Dir(ps), "Modules"), "TRIPOL_SETUP_EXE="+executable)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	// GUI executables do not reliably inherit valid console handles.
	// The explicit diagnostic file is also usable by unattended tests.
	if *logPath != "" {
		f, err := os.OpenFile(*logPath, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0600)
		if err != nil {
			return err
		}
		defer f.Close()
		cmd.Stdout = f
		cmd.Stderr = f
		err = cmd.Run()
		if err != nil {
			fmt.Fprintln(f, "Launcher:", err)
		}
		return err
	}
	if _, err := os.Stdout.Stat(); err == nil {
		cmd.Stdout = os.Stdout
	}
	if _, err := os.Stderr.Stat(); err == nil {
		cmd.Stderr = os.Stderr
	}
	return cmd.Run()
}
func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, "TRIPOL Setup:", err)
		if e, ok := err.(*exec.ExitError); ok {
			os.Exit(e.ExitCode())
		}
		os.Exit(1)
	}
}
