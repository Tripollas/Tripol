package core

import "testing"

const datetimeR2Source = `import tripol.datetime
a=datetime.create(2024,1,31,hour:23,minute:59,second:59)
b=a.add_months(1)
show b.format("DD/MM/YYYY HH:mm:ss"),a.day
show b.add_years(1).iso()
show a.add_seconds(1).iso()
show b.add_days(-29).iso()
show datetime.from_unix(-1).iso()
show datetime.from_unix(0,-300).iso()
c=datetime.parse("2024-02-29T23:59:59-05:00")
show c.iso(),c.with_offset(0).iso()
show c.compare(c.with_offset(0)),c.diff_seconds(c.add_hours(1))
show c.start_of_month().iso(),c.end_of_month().iso()
show c.is_leap_year(),c.weekday(),c.day_of_year(),c.is_weekend()
show datetime.from_ordinal(1).iso(),datetime.from_ordinal(3652059).iso()
show datetime.parse("1970-01-01").to_unix()
show a.diff_days(b),a.add_minutes(1).iso()
show datetime.valid_time(24,0,0),datetime.valid_offset(841)
`
const datetimeR2Want = "29/02/2024 23:59:59 31\n2025-02-28T23:59:59Z\n2024-02-01T00:00:00Z\n2024-01-31T23:59:59Z\n1969-12-31T23:59:59Z\n1969-12-31T19:00:00-05:00\n2024-02-29T23:59:59-05:00 2024-03-01T04:59:59Z\n0 3600\n2024-02-01T00:00:00-05:00 2024-02-29T23:59:59-05:00\ntrue 4 60 false\n0001-01-01T00:00:00Z 9999-12-31T00:00:00Z\n0\n29 2024-02-01T00:00:59Z\nfalse false\n"

func TestDatetimeR2Calendar(t *testing.T) {
 runCase(t, datetimeR2Source, datetimeR2Want, false)
}
func TestDatetimeR2Invalid(t *testing.T) {
 runCase(t, `import tripol.datetime
try {a=datetime.create(1900,2,29)} catch code {show code}
try {a=datetime.parse("2024-0x-01")} catch code {show code}
try {a=datetime.parse("2024-01-01T24:00:00Z")} catch code {show code}
try {a=datetime.parse("2024-01-01T00:00:00+14:01")} catch code {show code}
try {a=datetime.from_unix(9223372036854775807)} catch code {show code}
try {a=datetime.create(1,1,1).add_days(-1)} catch code {show code}
`, "12\n12\n12\n12\n12\n12\n", false)
}
func TestDatetimeR2WebCompile(t *testing.T) {
 if _,err:=CompileWeb(datetimeR2Source);err!=nil {t.Fatal(err)}
}

func TestDatetimeR2Clock(t *testing.T) {
 runCase(t, `import tripol.datetime
a=datetime.now()
show a.year>=2020,a.offset_minutes
show datetime.today().hour,datetime.today().minute
show datetime.now(-300).offset_minutes
show datetime.unix()>=1577836800
show datetime.parse("2024-01-15T12:00:00Z").in_zone("America/New_York").iso()
show datetime.parse("2024-07-15T12:00:00Z").in_zone("America/New_York").iso()
show datetime.parse("2024-07-15T12:00:00Z").in_zone("America/Bogota").iso()
show datetime.parse("2024-07-15T12:00:00Z").in_zone("Europe/Madrid").iso()
try {a=datetime.now("Invalid/Zone")} catch code {show code}
`, "true 0\n0 0\n-300\ntrue\n2024-01-15T07:00:00-05:00\n2024-07-15T08:00:00-04:00\n2024-07-15T07:00:00-05:00\n2024-07-15T14:00:00+02:00\n12\n", false)
 if _,err:=CompileWeb(`import tripol.datetime
show datetime.now().year
show datetime.parse("2024-07-15T12:00:00Z").in_zone("America/New_York").iso()
`);err!=nil {t.Fatal(err)}
}
