package core
import "testing"

func TestTextR2Strings(t *testing.T) {
 runCase(t, `import tripol.text
show text.upper("Hola, España 😀"),text.lower("ÁÉÑ")
show text.capitalize("hOLA"),text.title("hola MUNDO")
show text.reverse("aé😀"),text.length("aé😀"),text.size("aé😀")
show text.trim("  hola  "),text.repeat_text("ab",3)
show text.replace("a-b-a","a","x"),text.replace_first("aba","a","x"),text.replace_last("aba","a","x")
show text.last_index_of("ababa","ba"),text.count("aaaa","aa"),text.remove("a-b","-")
show text.insert("ab",1,"X"),text.before("a:b",":"),text.after("a:b",":"),text.between("[ok]","[","]")
parts=text.split("a,,b",",")
show len(parts),parts[0],parts[1]=="",parts[2],text.join(parts,"|")
w=text.words("  uno  dos ")
show len(w),w[0],w[1],text.word_count("a b")
show text.line_count("a\r\nb\n"),text.normalize_spaces("  a  b ")
show text.is_numeric("123"),text.is_alpha("España"),text.is_alphanumeric("A1"),text.is_blank("  ")
show text.is_upper("Á"),text.is_lower("ñ"),text.equals_ignore_case("HOLA","hola")
show text.pad_start("x",3,"0"),text.pad_end("x",3,"."),text.center("x",3,"-")
show text.truncate("aé😀",2),text.remove_accents("Árbol"),text.slug("Mi canción"),text.valid_utf8("😀")
`, "HOLA, ESPAÑA 😀 áéñ\nHola Hola Mundo\n😀éa 3 7\nhola ababab\nx-b-x xba abx\n3 2 ab\naXb a b ok\n3 a true b a||b\n2 uno dos 2\n2 a b\ntrue true true true\ntrue true true\n00x x.. -x-\naé Arbol mi-cancion true\n", false)
}
func TestTextR2Invalid(t *testing.T) {
 runCase(t,`import tripol.text
try {show text.repeat_text("x",-1)} catch code {show code}
try {x=text.split("x","")} catch code {show code}
try {show text.insert("é",1,"x")} catch code {show code}
try {show text.pad_end("x",3,"ab")} catch code {show code}
`,"12\n12\n12\n12\n",false)
}
func TestTextR2WebCompile(t *testing.T) {
 if _,err:=CompileWeb(`import tripol.text
show text.upper("España"),text.reverse("aé😀")
parts=text.split("a,b",",")
show text.join(parts,"-"),text.slug("Mi canción")
`);err!=nil {t.Fatal(err)}
}

func TestTextR2StringMethods(t *testing.T) {
 source := `import tripol.text
message="  hola mundo  "
show message.trim().upper()
show "España".lower()
show "aé😀".length()
show "x".pad_start(width:3,pad:"0")
parts="a,b".split(",")
show text.join(parts,"-")
show "Mi canción".slug()
`
 const want = "HOLA MUNDO\nespaña\n3\n00x\na-b\nmi-cancion\n"
 for _,profile:=range []string{"nano","balanced","turbo","debug"} {
  t.Run(profile,func(t *testing.T){got,bad:=hyperRun(t,source,profile);if bad||got!=want {t.Fatalf("%q %v",got,bad)}})
 }
 if _,err:=CompileWeb(source);err!=nil {t.Fatal(err)}
}
