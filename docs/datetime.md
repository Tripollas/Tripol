# DATETIME R2 — BIBLER v0.30 development

18 module functions and 20 DateTime methods. Gregorian years 1–9999; seconds precision; fixed UTC offsets in minutes, from -840 to +840. Default offset is UTC (0), not the system timezone. Wall clock and a limited named-zone transition snapshot are supported. No leap seconds. Methods return new objects, not changes to the original; fields are readable and should not be mutated directly.

18 funciones de módulo y 20 métodos. Calendario gregoriano, años 1–9999 y precisión de segundos. El desplazamiento UTC se indica en minutos (por defecto 0). Reloj civil y selección limitada de zonas IANA. Las operaciones devuelven nuevos objetos; no modifiques los campos directamente.

```tripol
import tripol.datetime

fecha=datetime.create(2024,1,31,hour:18,offset_minutes:-300)
show fecha.year
show fecha.add_months(1).format("DD/MM/YYYY")
show fecha.iso()
otra=datetime.parse("2024-02-29T18:00:00-05:00")
show otra.with_offset(0).iso()
show otra.to_unix()
show fecha.diff_days(otra)
```

- create(year,month,day,hour=0,minute=0,second=0,offset_minutes=0), parse(value), from_ordinal(value), from_unix(value,offset_minutes=0), valid_time(hour,minute,second), valid_offset(offset_minutes).
- DateTime: year, month, day, hour, minute, second, offset_minutes.
- Formatting: format(pattern), iso(), tokens YYYY MM DD HH mm ss Z; other bytes are literal. ISO output includes Z or a numeric offset. parse accepts YYYY-MM-DD, YYYY-MM-DDTHH:mm:ss (or space separator), and optional Z or ±HH:mm; no suffix means UTC.
- Calendar: weekday() (Monday=1), day_of_year(), is_weekend(), is_leap_year(), add_days(n), add_months(n), add_years(n), start_of_month(), end_of_month(). Months/years clamp to the last valid day. Month boundaries use 00:00:00 and 23:59:59.
- Time: add_hours(n), add_minutes(n), add_seconds(n), to_unix(), with_offset(minutes) (same instant). Negative Unix timestamps are supported.
- Comparisons: diff_days(other) is signed local calendar day difference (other minus self); diff_seconds(other) is signed elapsed seconds; compare(other) is -1, 0 or 1 by instant.
- Invalid inputs and range overflow raise a recoverable assertion. Existing scalar functions remain unchanged: leap, days_in_month, valid, day_of_year, ordinal, weekday, days_between.

## Wall clock and named zones / Reloj civil y zonas
```tripol
import tripol.datetime
show datetime.now("America/Bogota").format("DD/MM/YYYY HH:mm:ss")
show datetime.today().iso()
show datetime.utc().iso()
show datetime.unix()
```
UTC is the default, and integer offsets in minutes are supported. Named zones use a bundled transition snapshot derived from the host Intl timezone database for 2000–2050 (inclusive): America/Bogota, America/New_York, America/Los_Angeles, Europe/Madrid, Europe/London, Asia/Tokyo, Asia/Kolkata, America/Mexico_City, America/Sao_Paulo, Australia/Sydney. UTC/Etc/UTC are unrestricted. Unsupported names and out-of-range named-zone instants raise an assertion. This is not the complete IANA database; future legislative changes require updating the snapshot. A DateTime stores an offset, not a zone identifier; reapply in_zone after arithmetic to refresh daylight-saving offset. today(zone) returns midnight using the offset of the current instant, not a separately resolved midnight DST offset.
