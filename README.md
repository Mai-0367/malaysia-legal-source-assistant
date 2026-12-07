# Malaysia Legal Source Assistant

A small, source-grounded legal information assistant for **Peninsular Malaysia and Labuan employment rules** and **Malaysia traffic summons procedures**. It retrieves a reviewed answer card from official government sources, shows the source beside the answer, and abstains when the question is outside its coverage.

This is an independent portfolio project built in December 2026. The evaluation uses synthetic examples defined in this repository.

## What it does

- Answers selected questions in Chinese or English about working hours, leave, labour complaints, and JPJ/PDRM summons procedures.
- Uses a transparent weighted retrieval algorithm over reviewed answer cards. No paid API key, model download, or user account is needed.
- Links every answer to an official source and displays its review date and jurisdiction.
- Declines unsupported questions, including employment law questions about Sabah or Sarawak, instead of guessing.
- Keeps questions in memory for one request only; no question history is stored.

## Run locally

Requires Python 3.9+ and no third-party packages.

```bash
python3 app.py
```

Open <http://127.0.0.1:8765>. To use another port: `python3 app.py --port 8766`.

Run checks:

```bash
python3 -m unittest discover -s tests -v
python3 evaluate.py
```

## Design

1. `data/knowledge.json` contains short, reviewed answers and official source links. It intentionally stores paraphrases, not a scrape of full statutes.
2. `assistant.py` normalizes Chinese and English input, matches keyword phrases, ranks answer cards, and applies jurisdiction and confidence checks.
3. `app.py` serves a small JSON API and responsive UI from the Python standard library.
4. `tests/` and `evaluate.py` check retrieval, refusal, source attribution, and API behavior. Evaluation cases are hand-authored examples, **not** a claim of real-user validation.

This is retrieval-based information support, not a generative LLM or legal advice service. It cannot assess evidence, calculate entitlement for an individual contract, or decide whether a summons is valid. For a real case, use the linked agency or a qualified Malaysian legal professional.

## Coverage and official sources

The data was reviewed on **2026-12-07**. The answers are intentionally narrow. Each card has its own direct link; main sources include:

| Topic | Source |
| --- | --- |
| Employment Act 1955 amendment and geography | [Department of Labour Peninsular Malaysia (JTKSM)](https://jtksm.mohr.gov.my/sites/default/files/2023-02/Employment%20Act%20%28Amendment%29%202022%20.pdf) |
| Annual leave | [JTKSM leave guidance](https://jtksm.mohr.gov.my/sites/default/files/2023-06/BPP2023%20-%20Cuti.pdf) |
| Labour complaint channels and documents | [JTKSM complaint procedure](https://jtksm.mohr.gov.my/en/services/labour-complaint/acts-guidelines) |
| JPJ summons payment and court route | [Road Transport Department (JPJ)](https://www.jpj.gov.my/en/how-to-pay-jpj-summons/) |
| Incorrect PDRM summons record | [MyBayar PDRM FAQ](https://mybayar.rmp.gov.my/en/page/faq) |

The Employment Act material here covers **Peninsular Malaysia and the Federal Territory of Labuan**. Do not apply it to Sabah or Sarawak without checking their separate labour legislation. Sources and procedures may change after the review date; re-check official pages before relying on an answer.

## API

`POST /api/ask` with JSON:

```json
{"question":"公司一周最多可以安排多少工作小时？","domain":"employment"}
```

The response contains `status` (`answered` or `abstained`), `answer`, `sources`, `jurisdiction`, `reviewed_on`, and `reason`. `GET /api/health` reports basic status.

## Roadmap

- Add more reviewed source cards and a dated source refresh workflow.
- Add a separate, opt-in LLM answer layer only after tests can verify that every generated factual sentence maps to retrieved sources.
- Have a qualified Malaysian legal reviewer check the content before any public-facing legal use.

## License

MIT for the code and original summaries. Linked government material remains with its respective publisher.
