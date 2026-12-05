# Cold email

Compliance: business-to-business only, real identity and address, one-line opt-out, honour it
immediately. Keep volume low and personalise the first line. See the AuditLift kit for the
full legal notes.

## Sequence A — the spoofing angle

**Subject:** `[Company] — anyone can send email as your domain`

> Hi [Name],
>
> I checked the public DNS for [domain]. There is no DMARC record, which means anyone can send
> an invoice or a payment request that appears to come from [company].
>
> The fix is one TXT record. I put the exact record and the rest of the check into a short
> report — happy to send it with no strings.
>
> Would that be useful?
>
> [Your name]
> [Company] · [address]
> Reply “stop” and I won't contact you again.

## Sequence B — the spam angle

**Subject:** `[Company] emails may be landing in spam`

> Hi [Name],
>
> Your SPF record ends in `~all` and there is no DMARC policy. Gmail and Outlook are likely
> treating some of your mail as suspicious — quotes, invoices, reminders.
>
> I can send a one-page report with the three records to fix and a score you can track. Free,
> no obligation.
>
> Interested?
>
> [Your name]
> [Company] · [address]
> Reply “stop” to opt out.

## Follow-up (day 3)

> Hi [Name], one more detail: [specific finding, e.g. “your DMARC policy is missing entirely,
> so reports and enforcement are both off”]. The full report is ready if you want it.
>
> [Your name]
> Reply “stop” to opt out.

## Close the loop (day 10)

> Hi [Name], I'll stop here so I'm not cluttering your inbox. If email deliverability becomes a
> problem, the check is free and the fix is usually an afternoon. Good luck with [project].
>
> [Your name]
> Reply “stop” and I'll remove you.

## Polish

**Temat:** `[Firma] — każdy może wysłać e-mail z Twojej domeny`

> Dzień dobry,
>
> Sprawdziłem publiczne DNS dla [domena]. Brak rekordu DMARC oznacza, że każdy może wysłać
> fałszywą fakturę lub prośbę o płatność „od” [firma].
>
> Poprawka to jeden rekord TXT. Mogę wysłać krótki raport z dokładnym rekordem i resztą
> sprawdzenia — bez zobowiązań. Czy będzie przydatny?
>
> [Imię i nazwisko]
> [Firma] · [adres]
> Jeśli temat nie jest istotny, proszę odpowiedzieć „stop”.

## Russian

**Тема:** `[Компания] — любой может отправить письмо от вашего домена`

> Здравствуйте,
>
> Я проверил публичный DNS для [домен]. Записи DMARC нет, поэтому любой может отправить
> поддельный счёт или просьбу об оплате от имени [компания].
>
> Исправление — одна TXT-запись. Могу отправить короткий отчёт с точной записью и остальной
> проверкой, без обязательств. Будет полезно?
>
> [Имя]
> [Компания] · [адрес]
> Если тема неактуальна, ответьте «стоп».
