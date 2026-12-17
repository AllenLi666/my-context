v1

## User Profile

The user works on restaurant supply-chain, finance/operations data, tax workflows, and Lumen business materials. Keep delivered artifacts separate from proposals, tests, and unverified claims.

## User preferences

No clearly reusable user-expressed preferences are established across distinct tasks.

## General Tips

Recheck volatile facts and do not retain secrets. For the historical tax collection tasks below, the authorized scope was read/download only.

## What's in Memory

### Document conversion

#### 2026-11-17

- rollout_summaries/2026-11-17T06-34-37-Vz2I-convert_three_docx_to_pdf_unsuccessful.md — Three Word files in Downloads (增值服务协议、工位使用承诺函、运营服务承诺函) still needed separate PDF exports; LibreOffice, Pages automation, and cupsfilter attempts failed, and originals were unchanged; thread_id=01a1e836-f395-7d73-80fb-0187b2ba140c
  - Project: `/Users/lichaopeng/Documents/Codex/2026-11-17/ban`.

### Receipt platform

#### 2026-11-14

- rollout_summaries/2026-11-09T03-16-52-ycUr-receipt_platform_header_fix_today_upload_and_pr9_quantity_co.md — Receipt header repair and deployment, upload timeout investigation, project rules, PR #9 and an unfinished quantity-column request; thread_id=01a1be4f-058f-7550-a408-da1121f4392b
  - Project: `/Users/lichaopeng/Documents/Codex/2026-09-12/pi/receipt-platform`; read its root `AGENTS.md` before working. The user supplied rules requiring branches from current main, tests and Chinese PRs, user review before merging, no patch/zip/installer delivery or direct server changes, and deployment only on explicit request. PR #8 for those rules was awaiting review; check current state.
  - User confirmed the manually deployed header fix; it was merged to main before the AGENTS rules. PR #6 was not merged after review found gaps.
  - PR #9: https://github.com/AllenLi666/receipt-platform/pull/9 — “今日上传” shows all receipts uploaded on the current Beijing date, newest first; tested but not yet merged or deployed at the time. The user's latest request was to continue on PR #9: identify table column headers and ignore unit-price and amount columns so ordered/received quantities are correctly recognized. The picture was unavailable and no implementation was recorded. Check current repository and PR status, apply the user's instruction in light of current project rules, and add appropriate prompt tests.
  - November 13 logs showed recognition timeouts, including retries, but did not establish how many were Huzhou failures or whether the cause was upstream latency or server networking. No code was changed for that investigation.

#### 2026-11-12

- rollout_summaries/2026-09-12T08-39-49-YpE4-receipt_platform_qwen_recognition_review_prefetch_github_han.md — Qwen receipt accuracy, original-image review and prefetch, persistent recognition jobs, GitHub synchronization and handoff; thread_id=01a094c5-d943-7752-8015-19de63803a38
  - Project: `/Users/lichaopeng/Documents/Codex/2026-09-12/pi/receipt-platform`. The user deployed packages through Aliyun Workbench with step-by-step guidance.
  - Qwen connectivity passed; revised quantity rules and image prefetch were deployed, but real-receipt accuracy and speed remained unverified.

#### 2026-11-09

- rollout_summaries/2026-11-09T16-06-50-e42T-receipt_platform_recognition_review_and_model_choice.md — Receipt recognition review, auto-confirmation workload concerns, and model selection discussion; thread_id=01a1c10f-f425-7653-8cbf-f0e1415fdaf3
  - The user objected to reviewing every high-confidence receipt; selective anomaly review was only discussed. Model routing and image support require current provider and configuration checks.


### Restaurant supply chain, documents, and operations data

#### 2026-11-06

- rollout_summaries/2026-11-06T07-17-48-PRwI-supply_chain_progress_two_slide_deadlines.md — Two-slide 大树餐厅 supply-chain testing update and proposed management directives; thread_id=01a1afb8-8947-7ba0-b2f7-8ad02e88fe68
  - Twelve of 24 stores were tested in week one; proposed November 13 and 20 deadlines awaited confirmation; final rendering was not recorded as checked.

#### 2026-11-02

- rollout_summaries/2026-11-02T09-08-17-1sDm-explain_minicpm_ocr_jev_private_deployment.md — Explains MiniCPM-OCR/Jev and a proposed 50–100-document private-OCR evaluation; use for receipt, invoice, inbound, or reimbursement processing; thread_id=01a19b84-3e91-7af0-b353-b764331a8490

#### 2026-10-29

- rollout_summaries/2026-10-29T07-27-17-cz2z-excel_item_code_cross_reference_history.md — Completed three Beijing-pricing/inbound item-code cross-reference workbooks; use to locate results or repeat matching; thread_id=01a1868e-570f-7662-8dcd-9c15aa2935db
- rollout_summaries/2026-10-29T03-30-52-1frK-supply_chain_item_acceptance_gantt_workbook.md — Excel tracker for supply-chain item-governance collection, normalization, pilot, rollout, and exceptions; thread_id=01a185b5-e567-7143-939a-db5d4e67487c
  - Ownership, dates, and statuses await entry.

#### 2026-10-28

- rollout_summaries/2026-10-28T09-12-11-ezEB-tcsl_report_api_and_meituan_billing.md — Completed a 26-store Tiancai Shanglong operating-detail export and pagination utility; thread_id=01a181c8-02eb-7ce2-9df6-f96f657df021
  - Project: `/Users/lichaopeng/Documents/Codex/2026-10-28/ban`; 725 rows downloaded. Meituan billing access was not confirmed.

#### 2026-10-23

- rollout_summaries/2026-10-23T07-39-25-ZIRv-compare_inbound_import_excel_files.md — Diagnosed likely structural/data differences behind an inbound-import Excel failure; use if the error message or files return; thread_id=01a167b3-48cf-7862-adfb-1843e25886bd
  - Hidden sheet `InStore` was absent and quantities were zero; root cause was unconfirmed.

### Tax collection and e-filing

#### 2026-10-28

- rollout_summaries/2026-10-28T03-31-39-FFD8-tax_e_filing_multi_entity_login_workflow.md — Verified enterprise-home-page login for Shaanxi and Jiangsu e-tax portals and recorded multi-entity constraints; use for authorized login continuation; thread_id=01a18090-3d8b-7d92-a5de-6c43598be926
  - Same-province switching observed; concurrent/cross-province sessions unverified; Nanjing entity-name discrepancy remains.

#### 2026-10-27

- rollout_summaries/2026-10-27T05-34-06-iPre-shaanxi_tax_filing_history_collection_computer_use.md — Read-only historical filing-statement download/extraction plan for 24 companies; use if browser control returns or the pilot resumes; thread_id=01a17bd9-ff85-7182-a971-36b407503a54
  - No statements or Excel were produced because browser control failed; verify active entity and download only—never submit, amend, or void.

### Lumen: strategy, collateral, and web deployment

#### 2026-11-19

- rollout_summaries/2026-10-21T12-27-27-sX9m-birdie_lumen_logo_pet_update.md — The active custom golf-bird pet 小流明 Birdie was updated with the user-supplied company logo after preview approval; use for pet or asset follow-up; thread_id=01a15e6e-43d3-7e01-8a2b-6d0431bb8ed0
  - Project: `/Users/lichaopeng/Documents/Codex/2026-10-21/pets-plugin-work-pets-openai-curated-2`; active pet ID `pet_6ad8b57828e88191b26606f4db04572f`. Final validation passed; preview and local backup are `outputs/birdie-lumen-logo-animation.gif` and `outputs/Birdie-lumen-logo-artifacts.zip`.

#### 2026-11-06

- rollout_summaries/2026-09-26T06-56-03-tKbc-lumen_fde_roadshow_business_registration_and_mobile_ppt_repa.md — Lumen FDE/restaurant-Agent roadshow materials, suggested registration draft, and corrected mobile-compatible PPT repair; use for Lumen strategy, company setup, or presentation follow-up; thread_id=01a0dc7f-e0da-7010-acef-9a691833d536
  - Project: `/Users/lichaopeng/Documents/Codex/2026-09-26/wo`; final deck in `outputs/ppt-repair/`, with two light gray logo marks per page. Strategy and registration are proposals; ¥100,000 is subscribed, not paid-in capital, and key details remain incomplete.

### Codex and network

#### 2026-11-20

- rollout_summaries/2026-11-20T03-02-29-N6S7-model_token_pricing_explanation.md — A Chinese explanation of model token pricing and example costs was given, but the original question and screenshot were not visible, so their relevance and prices cannot be verified from the record; thread_id=01a1f6e7-d00e-7f00-836a-0836035700db

#### 2026-11-12

- rollout_summaries/2026-11-12T02-33-16-nMb4-codex_cli_0_167_updates_2026_11.md — The user asked what changed in the new Codex version; the answer covered CLI releases through 0.167.2, without establishing the user's app or version; check current official release notes for follow-up; thread_id=01a1cd9a-2ef3-79a0-a2e6-b64d8d4181b6

#### 2026-11-08

- rollout_summaries/2026-11-08T02-19-27-4uFE-claude_background_file.md — Claude background file built from accessible summaries, not globally installed; thread_id=01a1b8f4-199a-7000-b4cd-af1e8cfb626e
  - Output: `/Users/lichaopeng/Documents/Codex/2026-11-08/wo/outputs/CLAUDE.md`.

#### 2026-11-07

- rollout_summaries/2026-10-22T10-43-52-fyFV-digitalocean_wireguard_vps_and_connectivity_troubleshooting.md — Unresolved WireGuard handshake and speed troubleshooting; private-key rotation was recommended but not evidenced; thread_id=01a16335-cdcb-7103-8bd0-d6796d6ebcf7

### Older Memory Topics

#### Ski travel

- rollout_summaries/2026-11-06T09-07-16-aJfI-powder_ski_destinations_shanghai_xinjiang_central_asia_europ.md — Powder destinations compared; plans unconfirmed and conditions require fresh checks.

#### Network, device, and software

- rollout_summaries/2026-10-23T11-34-55-OuQD-mac_disk_space_investigation_claude_vm_image.md — Disk-space investigation found a large Claude VM image; nothing was deleted; thread_id=01a1688a-e4ab-77e2-abfe-1b00aab327b7

#### Creative assets, company setup, and general research

- rollout_summaries/2026-10-24T13-28-49-ViCd-shanghai_caohejing_enterprise_bank_account_selection.md — Preliminary Caohejing business-account comparison; recheck branch pricing, location, and materials; thread_id=01a16e19-8736-7c40-94a7-6cc51b3c72a1
