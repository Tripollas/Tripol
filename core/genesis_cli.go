package core

import (
	"bytes"
	"context"
	"encoding/hex"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"
)

// The selected stage performs all compilation. The legacy driver returns
// hex over stdout; the current native driver writes its own executable.
func genesisCLI(args []string) {
	library := ""
	if n := len(args); n >= 5 && args[n-2] == "--stdlib" {
		var err error
		library, err = filepath.Abs(args[n-1])
		if err != nil {
			die("standard library directory: %v", err)
		}
		args = args[:n-2]
	}
	mode := ""
	output := ""
	switch len(args) {
	case 3:
		if args[2] == "--check" {
			mode = "check"
		}
	case 4:
		if args[2] == "-o" {
			output = args[3]
		}
	case 6:
		if args[2] == "-o" && args[4] == "--target" && (args[5] == "linux" || args[5] == "windows") {
			mode, output = args[5], args[3]
		}
	}
	if (mode != "check" && output == "") || (mode == "" && library != "") {
		die("usage: tripc self STAGE FILE -o OUTPUT [--target linux|windows] [--stdlib DIR] or tripc self STAGE FILE --check [--stdlib DIR]")
	}
	stage, e := filepath.Abs(args[0])
	if e != nil {
		die("%v", e)
	}
	src, e := filepath.Abs(args[1])
	if e != nil {
		die("%v", e)
	}
	if strings.ContainsAny(src, "\r\n") || strings.ContainsAny(output, "\r\n") || strings.ContainsAny(library, "\r\n") {
		die("invalid path for self")
	}
	st, e := os.Stat(src)
	if e != nil || !st.Mode().IsRegular() {
		die("self requires a regular source file")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, stage)
	cmd.Stderr = os.Stderr
	if mode != "" {
		cmd.Stdout = os.Stdout
		protocol := mode + "\n" + src + "\n"
		if mode != "check" {
			protocol += output + "\n"
		}
		cmd.Stdin = strings.NewReader(protocol + library + "\n")
		if e = cmd.Run(); e != nil {
			die("self stage failed: %v", e)
		}
		if mode == "linux" && runtime.GOOS == "linux" {
			if e = os.Chmod(output, 0755); e != nil {
				die("output permissions: %v", e)
			}
		}
		return
	}
	if st.Size() > 4096 {
		die("legacy hex driver accepts at most 4096 bytes; use the native driver with --target")
	}
	cmd.Stdin = strings.NewReader(src + "\n")
	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = os.Stderr
	if e = cmd.Run(); e != nil {
		die("self stage failed: %v", e)
	}
	if out.Len() > 140000 {
		die("self hex output limit")
	}
	image, e := hex.DecodeString(strings.TrimSpace(out.String()))
	if e != nil || len(image) < 120 || !bytes.Equal(image[:4], []byte{127, 69, 76, 70}) {
		die("invalid self ELF transport")
	}
	f, e := os.OpenFile(args[3], os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0755)
	if e != nil {
		die("output: %v", e)
	}
	_, e = f.Write(image)
	closeErr := f.Close()
	if e != nil || closeErr != nil {
		_ = os.Remove(args[3])
		die("failed writing self output")
	}
	fmt.Println("self ELF:", args[3], len(image), "bytes")
	if runtime.GOOS == "windows" {
		fmt.Println("Linux executable; run on Linux x86-64.")
	}
}
