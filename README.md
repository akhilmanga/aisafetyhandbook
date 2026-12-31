# AI Safety Handbook

Version 1.0, updated to 1 January 2027.

A bilingual field manual for AI safety: alignment, evaluation, control, interpretability, digital minds, ethics, hardware, compute verification, security, governance, the people and organisations in the field, and how to read the research.

The English site starts at `/`. The Chinese edition starts at `/zh`.

## PDFs

- English: **Download PDF** on `/` opens `/AI_Safety_Handbook.pdf` in a new tab. The English file is `public/AI_Safety_Handbook.pdf`. The same file is also shown at `/pdf`.
- Chinese: **下载 PDF** on `/zh` opens `/zh/AI_Safety_Handbook.pdf` in a new tab. The Chinese file is `public/zh/AI_Safety_Handbook.pdf`. The same file is also shown at `/zh/pdf`.
- The older addresses `/AI_Safety_Handbook_V1_Jan2027.pdf` and `/AI_Safety_Handbook_V1_Jan2027_CN.pdf` redirect to those files.
- In both PDFs, each heading in Contents opens the matching chapter or section.

## Run locally

```bash
npm install
npm run dev
```

The development server listens on port 43147 when started with:

```bash
npx next dev -H 127.0.0.1 -p 43147
```

## Rebuild the text and the PDFs

The chapter text was extracted from the January 2027 manuscript and then revised for sources current on 1 January 2027.

```bash
python3 scripts/extract_handbook.py
python3 scripts/revise_edition.py
python3 scripts/build_pdf.py
```

`build_pdf.py` needs Google Chrome.
