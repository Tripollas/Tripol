# TIME R2 — BIBLER v0.30 development

TIME measures durations and deadlines using a monotonic clock. It is not a Unix timestamp or wall clock. Existing six functions and their signatures remain available. New units: ms, s, min, h, d (24 hours). Integer input to to_ms, deadline and countdown must be nonnegative and fit signed int64. Invalid units and overflow raise an assertion. Formatting truncates fractional seconds and does not wrap hours at 24. Sleep blocks the calling thread; it is not an asynchronous delay.

TIME mide duraciones y plazos con un reloj monotónico, no la hora civil. Conserva las seis funciones anteriores. Unidades: ms, s, min, h, d (24 horas). Las duraciones enteras deben ser no negativas y caber en int64. Unidades inválidas y desbordamientos producen una excepción de aserción. El formato trunca fracciones de segundo y no reinicia las horas a las 24. Sleep bloquea el hilo; no es una espera asíncrona.

```tripol
import tripol.time

t=time.timer()
time.sleep(10,unit:"ms")
t.pause()
show t.elapsed()
show time.format(3661000,style:"human")
c=time.countdown(1,unit:"s")
show c.remaining()
```

Stopwatches start immediately; pause and resume are idempotent in state and report whether the state changed. Reset clears elapsed time and starts again. Countdown reset restarts the original duration. Objects are mutable and shared by aliases; use on the cooperative program thread. Calendar functions remain in tripol.datetime. Wall-clock timestamps and time zones are not included in this phase.

El cronómetro se inicia inmediatamente; pause y resume indican si cambiaron el estado. Reset borra el tiempo y vuelve a iniciar. La cuenta regresiva conserva su duración al reiniciar. Los objetos son mutables y se comparten mediante alias; úsalos en el hilo cooperativo. Las fechas permanecen en tripol.datetime. No se incluyen marcas Unix ni zonas horarias en esta fase.
