package core

import "testing"

func TestConsolidatedStandardLibraries(t *testing.T) {
 runCase(t, `import tripol.collections
import tripol.arrays
import tripol.bits
import tripol.binary
import tripol.encoding
import tripol.crypto
import tripol.math
import tripol.time
import tripol.web
s=collections.stack_create(2)
show collections.stack_push(s,7),collections.stack_pop(s)
q=collections.queue_create(2)
show collections.queue_push(q,9),collections.queue_pop(q)
h=collections.heap_create(3)
collections.heap_push(h,8);collections.heap_push(h,2)
show collections.heap_pop(h)
d=collections.dictionary_create(2)
show collections.dictionary_set(d,"x",5),collections.dictionary_get(d,"x")
b=bits.bitset_create(10)
show bits.bitset_add(b,3),bits.bitset_contains(b,3),bits.bitset_count(b)
buf=binary.buffer_create(0);buf=binary.buffer_push(buf,11)
show binary.buffer_pop(buf)
show encoding.utf8_valid("hello"),crypto.sum8("A")
ordered=[1,3,5]
unsorted=[3,1,2]
show arrays.search_binary(ordered,3),arrays.sort_ascending(unsorted)
show math.vector_dot2(1.0,2.0,3.0,4.0),math.matrix_identity(2)
day=time.create(2024,2,29)
show day.iso()
response=web.parse_response("invalid")
show response.error`, "true 7\ntrue 9\n2\ntrue 5\ntrue true 1\n11\ntrue 65\n1 [1, 2, 3]\n11.000000 [1, 0, 0, 1]\n2024-02-29T00:00:00Z\ninvalid_response\n", false)
}
