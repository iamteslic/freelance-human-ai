# Objections

**1. “We use Google/Microsoft, so we're fine.”**
> The provider signs DKIM, but SPF, DMARC enforcement, DNSSEC and subdomain policy are still
> configured by you. Most domains we check have at least one gap.

**2. “Nothing has gone wrong yet.”**
> Spoofing is silent. You usually find out when a customer pays a fake invoice or your mail
> starts going to spam. The check takes seconds.

**3. “We don't send marketing email.”**
> Invoices, quotes and support replies are email. DMARC protects the From address customers
> trust; it is not about newsletters.

**4. “Can't our IT team do this?”**
> They can. The report gives them the exact records and a deployment order, so it takes an
> hour instead of a research project.

**5. “Is this legal? You looked at our DNS.”**
> DNS is public by design. No mailbox, login or private data was accessed.

**6. “Will this guarantee inbox placement?”**
> No. It fixes authentication and policy, which are necessary but not sufficient. Content and
> sending history also matter.

**7. “$49 for a PDF?”**
> It is a diagnosis plus the exact records. A spoofed invoice or a week of missed order emails
> costs more. If it misses the mark, I refund it.

**8. “We'll do it later.”**
> DMARC at p=none is a one-line change and takes minutes. Moving to reject takes a few weeks of
> reports, so starting now matters.

**9. “Our agency handles it.”**
> Send them the report — it makes their job easier. Or use the white-label version.

**10. “We have multiple domains.”**
> That is the agency/monitoring tier. Ten domains are $299, and the monthly re-check catches
> drift.
