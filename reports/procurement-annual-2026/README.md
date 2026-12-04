# تقرير مجهودات إدارة المشتريات 2026

Two A3 landscape pages in the Bedayti identity, plus an Outlook 2019 draft.

```
python3 build_data.py "<path to إدارة المشتريات.xlsx>"   # -> data.json (all figures)
python3 build_report.py                                   # -> report.html
node render.js 2 && node render.js 1                      # -> out/page*.png, out/report-A3.pdf
python3 build_email.py                                    # -> out/email-outlook.eml (opens as an unsent draft)
```

Optional `savings.json` (`{"items":[{"k","v","basis","tag"}]}`) adds negotiation savings rows once quotation data exists.
Fonts (GE SS Two, Century Gothic subset) and logos come from the Bedayti design system.
