# DATETIME R2 — BIBLER v0.30 development

13 module functions (the original seven plus six) and 19 DateTime methods. Gregorian years 1–9999; seconds precision; fixed UTC offsets in minutes, from -840 to +840. Default offset is UTC (0), not the system timezone. No wall clock or named IANA time zones yet. No leap seconds. Methods return new objects, not changes to the original; fields are readable and should not be mutated directly.

13 funciones de módulo (las siete originales y seis nuevas) y 19 métodos. Calendario gregoriano, años 1–9999 y precisión de segundos. El desplazamiento UTC se indica en minutos (por defecto 0). Sin reloj civil ni zonas IANA por ahora. Las operaciones devuelven nuevos objetos; no modifiques los campos directamente.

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
