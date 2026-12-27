# How the site meets the app standard

The standard is `app-standard` of the harness, with the profile in `.agents/app-profile.json`. 139 items: 102 met, 8 partly, 8 exceptions, 21 that do not apply. `site`, `live` and `parts` are the checks in `web/test`.

## Exceptions

| Item | Asks | Here |
|---|---|---|
| B7.3 | Large text and interface graphics contrast is at least 3:1. | The name on the home page is cream on pink, 1.8:1, as asked for. It is 90 pixels tall or more, is repeated in the title of the page, and turns brown for visitors who ask their device for more contrast |
| B9.5 | A lab run of each core page on a throttled mobile profile records LCP at most 2.5 s, CLS at most 0.1 and Total Blocking Time at most 200 ms. | On an imitated slow phone line and processor: largest paint 1.6 to 2.0 s, jumps .005 or less. Blocked .5 to 1.3 s, because that machine has no graphics chip and draws the icing on the processor. Needs measuring on a real phone |
| B11.3 | Privacy and terms pages exist. | Privacy exists. In place of terms the summary says to talk to Charmaine about price and the rest: deposits and cancelling are hers to decide |
| B12.2 | A newcomer can find guidance toward the first result when they look for it, without a forced tour. | No guidance page: the site was asked to explain nothing that can be seen |
| B14.6 | Dark and light themes are equal: every screen meets B7.2 and B7.3 contrast in both, has no light-only surface, image or chart, and sets color-scheme. | One theme: the page is a sheet of pink icing |
| EN1.12 | Interface tests find elements by role, label or visible text, as a person or screen reader would, never by CSS class or internal structure. | Some checks find things by class, because the icing is drawn from those |
| LB3.1 | A detail view shows every field with its label, and an empty field reads Not set. | A cake shows its occasion, year and details without labels, as asked: no needless words |
| FF1.5 | Before the first step of a multi-step task, the app says what the task is for, what to have ready, how long it takes and what it costs. | What it costs and how long it takes are not known yet |

## Partly met

| Item | Asks | Here |
|---|---|---|
| B1.2 | A fresh judge finds the app does what PRODUCT.md, SPEC.md and Douglas's asks say. | Checked by the builder against docs/INTENT.md and by a separate reader of the code, whose findings are fixed. Douglas has yet to judge https://charmaines-cakes.vercel.app |
| B12.4 | Each core flow has had a task-based usability pass with the time taken and the steps where the tester hesitated or erred, and each of those steps is fixed or logged. | A tester that had not seen the site or its code tried five tasks at phone size in fondant; a second began the same at computer size in frosting, and the builder finished its keyboard order (`docs/round-2/AUDIT.md`). What stopped them is fixed. Still to do: a person. On December 26 two more went through the live site, one by touch at phone sizes and one by mouse and then keyboard alone: icing that burned out to white on scrolling, a home page cut off on short phones, a Continue under the edge at 1280 by 800, and a number of people changed without a word. All four are fixed and each has a test |
| EN1.5 | A bug fix first states the weakness it showed as a spec, and lands with a test of that spec that fails on the code before the fix and passes after it. | Since December 25, and asked for in `AGENTS.md` |
| EN1.14 | Each spec keeps only the tests that each catch a break the others miss: a test that catches nothing new when its spec's code is broken on purpose is merged into another or cut, and a spec row added to justify a test names the ruling or user-visible behaviour it protects. | Sixty-nine rules are broken on purpose by `web/test/faults.mjs`; checks that overlap have not been cut |
| EN6.1 | When an agent builds a change, the tests that define it are committed, and seen failing, before the implementation, and the implementing agent's brief marks those test paths read-only. | Checks were written with the code, not before it |
| EN6.2 | The implementing agent cannot edit or delete a committed test without an explicit allow: a hook or deny rule blocks writes to test paths during the build. | No hook in this repository |
| EN6.3 | Every change to an existing test carries one line saying whether the test or the code was wrong, and why. | Said in the commit, and asked for in `AGENTS.md` |
| EN6.9 | Before a change is called done, the agent uses the running product as a user would (runs the CLI, calls the API, drives the page) and turns each bug it finds into a failing test. | Both looks used at phone and computer sizes, and in Safari in the iPhone simulator (`web/test/iphone.mjs`), which found a fault that is now a check |

## Met

| Item | Asks | Here |
|---|---|---|
| EN6.7 | An agent's claim that the tests pass carries the command it ran and that command's output, on the final head. | In the pull request, with the output of the last run |
| EN2.1 | Every change is reviewed before it merges, by a person or a separate reviewing agent, and approved when it improves the code's health. | Every change since December 24 has been read by a separate reader; what they found is fixed, with checks |
| EN6.4 | The agent's brief gives it a way to stop and flag the task for a person when the tests and the spec disagree, instead of making the tests pass. | `AGENTS.md`, Changing code: stop and ask Douglas |
| EN6.5 | Some acceptance tests are held back from the building agent and run after it stops; their result is reported beside the visible tests. | Thirty-three acceptance tests were written from the spec alone by a tester that had not seen the code or its checks, and run after the builder had stopped. They found eight faults that `npm test` had missed (`docs/round-2/AUDIT.md`, Held-back tests) |
| EN6.8 | A reviewer that did not build the change, with no edit tools, checks the diff against the spec and flags every edit the change did not need. | A reader without edit tools checked the changes of December 25 against the spec, and the repairs that followed; the findings are fixed (`docs/round-2/AUDIT.md`) |
| EN1.6 | No test sleeps for a fixed time: it waits on a condition, and code that reads the time takes an injected or fake clock. | The checks wait for what they need to see (`web/test/wait.mjs`), with a deadline. `look` and `speed` are tools for a person, not checks |
| EN1.9 | Each change runs the tests it reaches, with a fallback that runs everything when selection cannot tell, and that run finishes within 5 minutes on the developer machine; the full suite runs on a schedule. | `npm test` runs everything in about eight minutes; the checks a change reaches take about two; `quick` runs less. `.github/workflows/checks.yml` runs everything on each pull request, and weekly once it is on the main branch |
| EN3.2 | A dependency-update tool and a known-vulnerability scan run on a schedule or before each merge, and each alert is fixed or dismissed with a recorded reason. | `npm audit` runs on each pull request, and weekly once on the main branch; Dependabot proposes updates from then too |
| EN1.8 | A test that fails and then passes on rerun is reported as flaky, never as a pass, and is fixed or quarantined with an owner and a date. | `npm test` runs a failed step once more; if it then passes it is named unsteady and the run still fails |
| EN6.6 | A test an agent wrote is kept only if it passes on repeated runs and fails when the code it covers is broken on purpose (a seeded fault or mutant). | `node web/test/faults.mjs` breaks 69 rules one at a time in a copy; 66 were noticed in the last full run on December 27, and the three added since on their own. The first run missed one, content cut off on a small phone, which led to a better check and two repairs |
| B1.1 | Every core flow named in SPEC.md runs end to end. | `npm test` |
| B1.3 | PRODUCT.md names who the app is for and why it exists. | docs/PRODUCT.md |
| B2.1 | A control reacts within 0.1 s. | A press sinks the button in the next frame drawn |
| B2.2 | Any wait over 1 s shows progress. | The opening is the progress; on a slow line the plain words show after .9 s |
| B2.3 | Work over 10 s can be left running or cancelled. | Nothing takes that long; one tap skips the opening |
| B3.1 | Every data region has loading, empty and error states built from the app's own components, and a loading state that lasts over 1 s is a skeleton at the final layout's size, not blank space. | Plain words and pictures first at the size of the final page; a page that fails says so |
| B3.3 | An empty state says what belongs there and offers one action. | The summary marks what is not answered, with Add beside it |
| B4.1 | No uncaught errors on the core flows. | `site`, `live d` |
| B4.2 | An error message says what happened and what to do next. | `js/order.js`, `missing` |
| B4.3 | A failed action can be retried without retyping. | `live b` |
| B4.4 | Every error dialog or notice offers a way out, such as dismiss or cancel, so the reader can continue without reloading. | Mistakes are in the page and clear themselves; a page that fails links to the cakes |
| B5.1 | Nothing typed is lost on reload, back or crash. | `live b`: answers are kept as they are typed |
| B5.2 | Reversible actions can be undone; only irreversible ones ask to confirm. | Start again can be undone. `live b` |
| B5.3 | Stored data has a restore that has been tested. | `web/tools/orders.mjs` saves every order with its pictures and puts them back. Done on the live store on December 25 with a sample; `live f` |
| B6.1 | The user always knows where they are and how to get back. | The menu, the count on each step and each cake, and Back |
| B6.2 | Each view has its own URL and a unique title. | `live a`: 65 addresses, each with its own title |
| B6.4 | On every page the navigation marks the current place, and a 404 inside a section keeps the app's navigation and links back into that section. | Pressed in and `aria-current`; the 404 page has the menu |
| B7.1 | Core flows work by keyboard alone, with visible focus. | `site`: the whole order by keyboard |
| B7.2 | Text contrast is at least 4.5:1. | Chocolate on pink, measured in the drawn icing: 4.7:1 at its weakest |
| B7.4 | Zero axe violations at WCAG 2.2 AA. | `live c`: none on 11 pages, iced and plain |
| B7.5 | Pointer targets are at least 24 px. | `site`: none under 44 |
| B7.7 | Every non-text element has a text alternative. | `live c` |
| B7.8 | Each page declares its language, and a passage in another language declares its own. | English throughout |
| B7.9 | Content that appears on hover or keyboard focus can be dismissed without moving the pointer or focus, stays while hovered, and stays until the pointer or focus leaves. | Nothing appears on hover |
| B7.10 | A press activates a control on release, so the user can cancel it by moving off the control before releasing. | Presses act on click |
| B7.11 | Where the order of a core screen's content changes its meaning, the screen-reader reading order follows the visual order. | The icing is drawn from the order of the page itself |
| B7.12 | Text stays readable and unclipped when the reader raises line height to 1.5, paragraph spacing to 2 times the font size, letter spacing to 0.12 and word spacing to 0.16 times the font size. | `live c` |
| B7.13 | Under prefers-reduced-motion: reduce, no animation hides, delays or blocks content or an action: scroll-in reveals show their content at once, travel and scale become a fade, and no control waits for an animation to end. | `site` |
| B8.1 | No horizontal scroll or clipped text at 320, 768 and 1440 px. | `site`, `live c` |
| B8.3 | Layout holds at 200% text zoom. | `live c` |
| B8.4 | At 320 to 430 px wide, a fixed or sticky bar or dock never hides the focused control or the last content of a scroll region, and every interactive element is at least 44 px with 8 px between neighbours. | Nothing is fixed to the screen on a phone; 44 pixels or more, 8 apart |
| B9.1 | Nothing jumps around after it loads. | .005 or less, measured with `web/test/speed.mjs` |
| B10.1 | Uncaught errors and unhandled promise rejections are captured, by listeners installed before app code runs, with the release and the route. | Listeners in the page before any other script; release and route sent |
| B10.3 | Logs are structured, one JSON object per line. | `web/deploy/api/problem.js` |
| B11.1 | No secrets in the client bundle or the repository, checked by a secret scanner before each commit or merge. | Changed files scanned for keys before each commit; the site uses none |
| B11.2 | Security headers are set. | `live a` |
| B11.5 | Personal data is collected only where a feature needs it. | Name and a way to reply, kept in the browser |
| B12.3 | A first-time user reaches a useful result without help. | Home has two things to press, both lead somewhere useful |
| B13.1 | Copy is reread, with no machine vocabulary left. | Reread |
| B13.2 | One name per thing: the same concept uses the same word on every screen, in labels, headings, buttons, messages and docs. | Cake, order, occasion, idea: one word each |
| B14.1 | Visual design follows .agents/DESIGN.md and the project design language. | docs/DESIGN.md, docs/INTENT.md |
| B14.2 | Every style comes from tokens, and dark mode reuses them. | Colours, sizes, spaces and paces are lists at the top of `style.css` and in `js/pace.js`, checked by `parts` |
| B14.5 | Each screen region has one clear primary action, the only control in the accent fill. | One yellow button; the only other yellow is what is chosen |
| B15.1 | A fresh clone runs from one command, with its environment documented. | `npm start`, web/README.md |
| B15.2 | The deployed address responds. | `live a` against https://charmaines-cakes.vercel.app |
| B16.1 | The app uses no deceptive pattern: no preselected consent, hidden costs, confirmshaming, fake urgency or nagging, and cancelling is as easy as signing up. | Nothing to agree to, no prices, no pressure |
| B16.2 | Every screen offers a route to send feedback, and a sent message reaches the owner. | Every inner page ends with a way to write, and an order reaches its reader |
| DS1.1 | A significant app has a complete design language and design system: the design-language and design-system checks report no missing part. | docs/DESIGN.md, `js/parts.js`, `#/parts`. The tests compare them |
| DS1.2 | A gallery page shows every shared component in every state. | `#/parts`, both looks |
| DS1.3 | A test fails on a hand-made control (raw button, input or select) outside the component folder. | `parts` |
| MP1.1 | A generated MAP.md table lists every screen and the components it uses. | docs/MAP.md, checked by `parts` |
| EN1.1 | A smoke test drives the main flow end to end, and the whole suite runs and passes on the developer machine or by the agent before a pull request is opened or merged; no hosted CI service is required. | `npm test` |
| EN1.4 | Each test is named for the behaviour it protects and names the spec or requirement it covers; a test that covers none is cut. | docs/SPEC.md names the check for each rule |
| EN1.7 | Tests fake only what leaves the process (third-party services, email, payments, the clock); in-process code and the app's own local database run for real, and each fake has a test against the real thing. | Only the report of a fault is caught; everything else is real |
| EN1.10 | A test that guards speed counts work (renders, reads, spawns, queries) instead of asserting wall time. | Speed is measured apart from the checks, which never fail on time |
| EN3.1 | Dependencies are declared in a manifest with a committed lockfile, so a fresh install gets the same versions. | `package-lock.json` |
| EN4.1 | Config that varies between deploys (addresses, credentials, feature switches) is read from the environment, not written in code. | The address is given to the build; the orders password and where orders are mailed are in the host's environment |
| RD1.1 | A search result or in-site link opens at the heading it matched, not at the top of the page. | Pages are short and open at their heading |
| RD1.2 | At any scroll position the reader can see which section they are in, from a visible heading or a sticky section label. | Each page is one section with the menu at its head |
| RD1.3 | No link has generic text alone, such as 'click here' or 'read more', and no link has an empty accessible name. | `live c` |
| RD1.5 | A multi-page site gives at least two ways to reach any page, such as navigation, a contents list, a site map or search. | Menu, list, next and previous, and a sitemap |
| RD2.6 | Body text on reader pages is not justified, lines are at most 80 characters (40 for CJK), line spacing is at least 1.5 and paragraph spacing at least 1.5 times the line spacing, and readers can change the text and background colours. | Left aligned, 60 characters, 1.5 line height |
| RD4.3 | Printed articles keep the article text, the last-updated date and each external link's address, and drop navigation, sticky headers, ads and banners. | Print style: words and answers in black |
| LB2.1 | Each facet value shows its count under the current filters. | Each occasion shows its count |
| LB2.2 | Each active facet is listed and removed with one action. | One press on All |
| LB2.4 | Items with equal sort keys keep a fixed order, so paging never repeats or skips one. | Order is fixed in `js/cakes.js` |
| LB3.2 | Next and previous move through the current result list without returning to it. | `live b`: inside the chosen occasion too |
| LB3.3 | Opening an item from a search keeps the query visible, so the user can return to it. | The count under a cake leads back to the same list |
| FF1.1 | Each step asks one question, or one group of questions that a person answers together. | Seven steps |
| FF1.2 | A multi-step form shows each step's position as a count and names the step, where research or the step count shows it helps. | "2 of 7" |
| FF1.3 | Every input has a visible label associated with it, and placeholder text is never its only label. | `live c` |
| FF1.4 | Fields that ask for the person's own details declare their autocomplete purpose, so a browser can fill them. | Name and email |
| FF2.2 | Each error says what is wrong and the accepted form in one sentence, such as 'Enter an email like name@example.com'. | `js/order.js` |
| FF2.3 | After a failed submit, a summary above the form lists every invalid field, and each entry links to its field. | `live b` |
| FF2.4 | After a failed submit, focus moves to the error summary, and the summary is announced to assistive technology. | `live b` |
| FF2.5 | Required or optional fields are marked in text, such as '(optional)', never by colour or an asterisk alone, and the form says what the marker means. | The optional fields say so |
| FF2.6 | An error appears no earlier than when the person leaves the field or submits, and it clears once the field is valid. | On Continue, and cleared when put right |
| FF3.1 | The review step lists every answer once, and each Change link returns to the review at the same place. | `live b` |
| FF3.2 | The submit control sends one request, and it is disabled with a busy state until that request finishes. | `live f` sends one twice and finds it once |
| FF3.3 | The confirmation gives a reference the person can keep and repeats the answers that were sent. | `live f` |
| FF3.5 | A form time limit warns the person before it ends and offers more time, or the form sets no limit. | No limit |
| FF3.6 | A value the person already gave in this form is filled in, not asked for again, unless it must be confirmed. | A cake chosen earlier fills in the occasion |
| FF4.2 | A focused field is never hidden behind a sticky header, footer or fixed bar. | Nothing is fixed over the page; on a short page the last links rest at the bottom of the window, below everything else |
| FF4.3 | A form does not require creating an account before its first submission, unless the account is needed for the result. | No accounts |
| S-WEB.3 | Each client route has error containment: a render error shows that route's fallback and is reported, and the other routes stay usable. | `live d` |
| S-WEB.4 | A chunk that fails to load after a deploy shows a reload prompt, not a blank page. | The plain page stays and says so. `live d` |
| S-WEB.8 | Each client route has its own URL that loads directly, back and forward restore the previous view, and a route change moves focus to the new view and announces its title. | `live a`, `live b` |
| T-PD.3 | Logs hold no sensitive personal data: a scan of log output for planted personal values finds none. | Reports drop addresses; answers are never read. `live d` |
| T-PD.4 | Personal values stay out of URLs and request query strings. | `live b` |
| T-PUB.1 | The seo-tags and not-found-page site checks pass on the deployed address. | `live a` on the live address |
| T-PUB.3 | Every public route shows its content to a visitor who has not signed in. | All of them |
| T-PUB.5 | The app publishes a security contact, /.well-known/security.txt with Contact and Expires or a SECURITY.md. | SECURITY.md |

## Do not apply

| Item | Asks | Here |
|---|---|---|
| B5.4 | An export, where the app has one, contains exactly the records the current filtered view shows, or states that it exports all. | The copied order is the whole order |
| B11.6 | A server that fetches a URL a user supplied allows only listed hosts and schemes, checks the resolved address against permitted networks, and does not follow redirects. | No server fetches anything |
| B11.7 | Cross-origin access, where enabled, names exact allowed origins; no credentialed response allows * or echoes any Origin. | No cross-origin access |
| B11.9 | Responses carrying personal or account data are protected by access control and encryption, never by Cache-Control alone. | No personal data is ever answered |
| PL1.1 | A page that polls or auto-refreshes has a test that counts its data reads per refresh, and reads only what it shows. | Nothing polls |
| RD1.4 | Each search result shows the title, a one-line summary and the section path, so the reader can choose without opening it. | No search: 54 cakes and seven occasions |
| RD2.3 | Articles longer than one screen show reading progress that moves with the text the reader has reached. | No articles |
| RD2.4 | On a long article, a control that returns to the top or to the contents is visible at the end without scrolling back. | No articles |
| RD2.5 | Text size and theme choices persist across pages on the same site for the same reader. | No such choices |
| RD3.1 | The contents lists every level-2 and level-3 heading in the article, in document order, and marks the current section. | No articles |
| RD3.3 | Each search snippet highlights the matched term. | No search |
| RD3.4 | The search field is labelled, and the result count is announced when it changes. | No search |
| RD4.4 | Each article shows a user-visible last-updated date, featured prominently. | No articles; the privacy page has its date |
| LB1.1 | A result list appears within 1 s of the last keystroke in the search field. | No search |
| LB1.2 | Search matches title, tags and text, and each result says which field matched. | No search |
| LB2.3 | The sort control names its field and direction and keeps the active filters. | No sorting |
| LB4.1 | Selecting several items shows the count selected and the actions that apply to all of them. | Nothing to edit |
| LB4.2 | A bulk edit names how many items it changes before it applies, and the whole edit can be undone in one action. | Nothing to edit |
| LB4.3 | A bulk action is disabled when no items are selected. | Nothing to edit |
| LB5.1 | An import report lists rows accepted and rejected, with a reason for each rejection, before any change is committed. | No import |
| LB5.3 | Importing an item that duplicates an existing one asks to skip, replace or keep both. | No import |
