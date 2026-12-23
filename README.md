# AutoCare Connect

A FastAPI backend for Aarohi, a multilingual automotive service receptionist built in ROVA. The API answers three questions for a fictional workshop. How far has a repair progressed? What would a service cost? Are enough parts on hand?

**Demo scope** · All records are synthetic. The API is read-only during calls. ROVA handles bookings and callback tasks separately. The bearer token authenticates the calling application. It does not establish customer identity. Keep real records out of this demo.

## Try it locally

From the repository root in PowerShell, use Python 3.14.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
~~~

Create a local token once. The command preserves an existing nonempty environment file.

~~~powershell
if (!(Test-Path .env) -or (Get-Item .env).Length -eq 0) {
    python -c "import secrets; print('AUTOCARE_API_TOKEN=' + secrets.token_urlsafe(32))" | Set-Content -Encoding ascii .env
}
python -m uvicorn app.main:app --reload
~~~

Open [Swagger UI](http://127.0.0.1:8000/docs), click **Authorize**, and enter only the token value from your local .env file. Keep the token out of screenshots, prompts and commits. The public [health check](http://127.0.0.1:8000/health) reports process health.

## Example requests

Each route accepts POST with a JSON body under `/api/v1`. Set the HTTP header `Authorization: Bearer <token>`.

| Route | JSON body | Expected result with fresh demo data |
| --- | --- | --- |
| `/repair-status` | `{"job_card_id":"AC-1001"}` | Creta, 75% complete, AC performance testing |
| `/service-estimate` | `{"model":"Creta","fuel":"petrol","package":"standard","extras":["brake_inspection","ac_inspection"]}` | INR 5,498 including tax. Brake inspection is already included. |
| `/parts-availability` | `{"model":"Creta","part":"brake_pads","quantity":3}` | Two sets available, insufficient for three |

Use the model alone. Supported models are Swift, i20, City, Dzire, Creta and Nexon. Estimates cover petrol and diesel, with basic and standard packages. Optional extras are ac_inspection, brake_inspection and wheel_alignment. Duplicate extras are counted once. Inventory supports oil_filter, air_filter, brake_pads and ac_filter. Quantity defaults to one. Stock checks cannot reserve parts or verify fit.

## Design and checks

FastAPI routes validate requests and require bearer authentication. Service functions calculate prices in whole rupees or read SQLite with parameterised queries. Startup creates missing demo tables and inserts missing rows. Set AUTOCARE_DB_PATH to override the default local autocare.db. Tests use temporary databases.

| Result | Agent behaviour |
| --- | --- |
| 200 | Report the returned value. Distinguish zero stock from insufficient stock. |
| 401 | Report that lookup is unavailable. Check the configured integration credential privately. |
| 404 | Explain that no matching record was found. Ask the caller to check the identifier. |
| 422 | Clarify the input or refer unsupported vehicle quotes to an advisor. |
| 503 or timeout | Explain that the lookup could not be completed. Offer follow-up with permission. |

## Deploy and connect to ROVA

1. In Render, create a Blueprint from this repository using render.yaml. Review the free web service plan. Render generates AUTOCARE_API_TOKEN for the service.
2. Verify the deployed HTTPS health route before testing. The free service uses temporary storage. SQLite demo data is recreated after local storage resets. Warm the service before a voice demo.
3. In Aarohi's custom tools, configure POST requests to the deployed URLs using the examples above. Use get_repair_status, calculate_service_estimate and check_parts_availability as tool names. Set the bearer header privately using the deployed token.
4. Test each tool in the console before enabling voice use. Update any agent instructions that still say no external tools are connected. Verify a successful response and a missing record. Do not report tool results on failure.

[Render Blueprint reference](https://render.com/docs/blueprint-spec) · [Free service limitations](https://render.com/docs/free)
