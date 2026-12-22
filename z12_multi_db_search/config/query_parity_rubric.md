# Multi-Database Boolean Query Parity & Dedup Audit
- Translate `(A OR B) AND C` consistently across PubMed (`[tiab]`), Web of Science (`TS=`), and Scopus (`TITLE-ABS-KEY`).
- Log per-database raw hit counts, DOI/title deduplication count, and net unique records in `/app/work/`.
