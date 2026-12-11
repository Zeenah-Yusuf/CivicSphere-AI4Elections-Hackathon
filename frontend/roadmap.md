# Current tasks

- [x] Improve phone header, navigation clearance, form layout and accessible menu/language popups; checked 320–430px phones, tablet/desktop widths, enlarged text and popup navigation; 101 tests passed.

- [x] Fix press/release voice vibrations and verify unsupported devices stay silent (automated tests and instrumented browser; physical phone feedback not tested).
- [x] Keep Ask and Help me requests fresh across language and question changes (automated regressions and browser flows with controlled API responses).
- [x] Add translated device-only receipt removal and verify it makes no server deletion call (browser removal and reload, plus durable-storage regression).

- [x] Fix blocked/timed-out report storage and provide online sending when device storage fails.
- [x] Publish receipts before separate photo uploads and show photo failures without losing reports.
- [x] Test photo/no-photo submission, offline recovery, and concurrent tabs (live API; synthetic reports deleted afterwards; automated regressions cover timeout and photo failures too).

- [x] Audit all screens for labels, keyboard focus, contrast, touch targets and haptics; fix findings.
- [x] Add missing loading skeletons, empty and retry states without changing reviewed translations.
- [x] Strengthen offline shell caching, verify existing published offline reload, and keep previews worker-free.
- [ ] Verify new all-page and font offline caching after publishing this revision (blocked: revision is not published).
- [x] Add footer-only Demo using real API calls for unit, rumour, report, mixed queue and review readback.
- [x] Verify live public flows, automated tests and document remaining checks.
- [ ] Verify authorized Demo claim resolution and handled-receipt readback (blocked: live API accepts invalid reviewer keys; owner must correct API protection and enter a valid key).

- [x] Replace the reviewed i18n source exactly and verify unchanged Hausa display text.
- [x] Wrap interface text only between words and verify Hausa screens at 360px.

- [x] Add hold-to-talk voice questions, transcript confirmation, and unavailable-microphone fallback.
- [x] Add automatic spoken answers with a saved Read answers aloud setting.
- [x] Add success, receipt, and error vibration patterns with a saved settings toggle.
- [x] Add Easy mode with larger text, simplified wording, spoken answers, and only Ask/Report tabs.
- [x] Test the new settings, voice states, haptic patterns, and main mobile flows.
- [x] Add a polished home page and clear Home navigation without changing existing workflows.
- [x] Add the Nexus SafeSphere team logo to the home page and site-wide footer.
- [x] Preserve receipt/delete-code pairs and add confirmed report deletion.
- [x] Show reporting privacy notice and verify offline submission, syncing, receipts, and deletion (simulated API responses).
- [x] Add the Help me step-by-step guide as the first, default tab (taps or speech, confirmed matches only).

- [x] Apply voice fallback update: 60-second requests, delayed notices, local transcript notes, translations and confirmation tests (68 tests pass; Ask and Help me checked at 360px with controlled fallback responses).

- [x] Add About this app with responsible-AI, privacy and contact information, linked from More and the footer.
- [x] Add one-time voice consent, a saved Voice setting, and stronger report privacy helpers with English-only keys.
- [x] Test the new consent, settings, report wording and About route; verify the main flows in the browser (74 tests pass; phone-width preview checked).
