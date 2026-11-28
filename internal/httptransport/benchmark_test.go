package httptransport

import (
	"context"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

// Profile the launcher's request decoding, pool, network and response encoding
// with a controlled 512-byte response. The subprocess benchmark measures the
// complete path through the native program and IPC.
func BenchmarkLoopbackFrame(b *testing.B) {
	body := strings.Repeat("t", 512)
	upstream := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprint(w, body)
	}))
	defer upstream.Close()
	ctx := context.Background()
	spec := []byte(fmt.Sprintf(`{"url":%q,"method":"GET"}`, upstream.URL))
	var service Service
	defer service.Close()
	b.ReportAllocs()
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		reply := service.Handle(ctx, "send2", spec)
		if len(reply) < len(body) || reply[0] != '@' {
			b.Fatal(string(reply))
		}
	}
}
