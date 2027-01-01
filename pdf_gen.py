"""Downloadable PDF of every saved Kerala 22K rate: gold-rate-kerala-history.pdf. Built from data.json only.
Same data gives the same bytes, so the file is committed only when a rate changes."""
import datetime as dt
import io
import os

FILE = "gold-rate-kerala-history.pdf"
ROOT = os.path.dirname(os.path.abspath(__file__))


def build(days):
    """Write the PDF. Returns True when the file changed."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, NextPageTemplate, PageBreak, PageTemplate,
                                    Paragraph, Spacer, Table, TableStyle)
    from reportlab import rl_config
    rl_config.invariant = 1                      # no clock time inside the file

    green, gold, pale = colors.HexColor("#0f3b2e"), colors.HexColor("#d8ae45"), colors.HexColor("#f4f1e6")
    W, H = A4
    M = 36
    ss = getSampleStyleSheet()
    h1, h2, body = ss["Title"], ss["Heading2"], ss["BodyText"]
    h1.textColor = h2.textColor = green
    body.fontSize, body.leading = 9, 12

    def n(v):                                     # Indian digit grouping
        s = str(int(v))
        if len(s) <= 3:
            return s
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        return ",".join([head] + parts + [tail])

    def day(k):
        return dt.date.fromisoformat(k).strftime("%d %b %Y")

    def sign(v):
        return "0" if not v else ("+" if v > 0 else "-") + n(abs(v))

    def table(rows, widths):
        t = Table(rows, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.5), ("FONT", (0, 1), (-1, -1), "Helvetica", 8.5),
            ("BACKGROUND", (0, 0), (-1, 0), green), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, pale]),
            ("LINEBELOW", (0, 0), (-1, 0), 1.2, gold), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6)]))
        return t

    keys = sorted(days)
    # daily records start on 1 December 2025; before that there is one mid-month rate a month
    daily = [k for k in keys if k >= "2025-12-01"]
    old = [k for k in keys if k < "2025-12-01"]
    change, prev = {}, None
    for k in daily:
        change[k] = None if prev is None else days[k] - days[prev]
        prev = k

    months, last_end = [], None
    for m in sorted({k[:7] for k in daily}):
        v = [days[k] for k in daily if k[:7] == m]
        months.append([dt.date.fromisoformat(m + "-01").strftime("%B %Y"), n(v[-1]),
                       "-" if last_end is None else sign(v[-1] - last_end), n(max(v)), n(min(v))])
        last_end = v[-1]

    def footer(c, doc):
        c.saveState()
        c.setFont("Helvetica", 7.5)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(M, 22, "keralagoldrates.in  |  22K (916) gold, Kerala board rate. Indicative; your jeweller's price can differ.")
        c.drawRightString(W - M, 22, "Page %d" % doc.page)
        c.restoreState()

    one = Frame(M, 36, W - 2 * M, H - 72, id="one")
    gap = 16
    cw = (W - 2 * M - gap) / 2
    two = [Frame(M + i * (cw + gap), 36, cw, H - 72, leftPadding=0, rightPadding=0, id="col%d" % i) for i in (0, 1)]
    buf = io.BytesIO()
    doc = BaseDocTemplate(buf, pagesize=A4, title="Kerala gold rate history (22K)", author="keralagoldrates.in",
                          subject="Daily 22K gold rate in Kerala")
    doc.addPageTemplates([PageTemplate(id="single", frames=[one], onPage=footer),
                          PageTemplate(id="double", frames=two, onPage=footer)])

    story = [Paragraph("Kerala Gold Rate History (22K)", h1),
             Paragraph("All figures in Indian rupees. Data up to %s. Source: the AKGSMA Kerala board rate as recorded by "
                       "keralagoldrates.in, one rate for each day (the rate is sometimes revised during a day). "
                       "1 pavan = 8 grams. Making charge and GST are not included." % day(keys[-1]), body),
             Spacer(1, 8), Paragraph("Month by month, per gram", h2),
             table([["Month", "Month end", "Change", "Highest", "Lowest"]] + months[::-1], [130, 90, 80, 80, 80])]
    if old:
        story += [Spacer(1, 12), Paragraph("January to November 2025: one mid-month rate each", h2),
                  table([["Date", "Per gram", "Per pavan"]] + [[day(k), n(days[k]), n(days[k] * 8)] for k in old[::-1]], [130, 90, 90])]
    story += [NextPageTemplate("double"), PageBreak()]
    for year in sorted({k[:4] for k in daily}, reverse=True):
        ks = [k for k in daily if k[:4] == year][::-1]
        rows = [["Date (%s)" % year, "Per gram", "Per pavan", "Change/g"]]
        rows += [[day(k)[:6], n(days[k]), n(days[k] * 8), "-" if change[k] is None else sign(change[k])] for k in ks]
        story += [CondPageBreak(90), Paragraph("Daily rates %s" % year, h2),
                  table(rows, [cw * .31, cw * .22, cw * .25, cw * .22]), Spacer(1, 10)]
    doc.build(story)
    data = buf.getvalue()
    path = os.path.join(ROOT, FILE)
    try:
        with open(path, "rb") as f:
            if f.read() == data:
                return False
    except OSError:
        pass
    with open(path, "wb") as f:
        f.write(data)
    return True
