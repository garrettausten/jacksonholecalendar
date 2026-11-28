# Crawl directions for the Jackson Hole kids' programs calendar

These directions describe how to find and read every place where Jackson Hole organizations post sign-ups for after-school clubs, classes and camps. They are written for an AI agent or a developer who maintains the listings on jacksonholecalendar.com. They come from a manual pass done on November 27, 2026, and were revised the same day after a first crawl of the plain-fetch sources, Peachjar and the Expanded Learning Collective directory.

The full list of sources lives in the Claude Sheet "Jackson Hole afterschool registration URLs." It is a Claude artifact, not a Google Sheet, so it will not turn up in a Google Drive search. Download it as a CSV and keep it in the repo as `sources.csv`. This file explains how to work through that list.

## 1. Goal

Build and maintain one list of kids' programs in Teton County, Wyoming. Each listing must link to the page where a parent actually signs up.

Start with Radical Minds Academy and Teton Tutors. Then work through the rest of the sources.

## 2. What to capture for each program

Save one record per program with these fields.

| Field | Notes |
| --- | --- |
| `title` | Use the program's own name. |
| `organization` | Use the provider's name. |
| `ages_or_grades` | Copy the range as written, such as "K-2" or "ages 7 to 12." |
| `start_date` and `end_date` | Use ISO dates. |
| `days` and `times` | Record the days of the week and the start and end times. |
| `location` | Record the building or school. |
| `cost` | Record the price, or "Free." |
| `registration_opens` and `registration_closes` | Many programs here fill by lottery or sell out, so these dates matter most. |
| `signup_method` | Use one of: online form, lottery, email, phone, portal, drop-in. |
| `signup_url` | Link to the page or form where a parent signs up. |
| `source_url` | Link to the page where the information was found. |
| `last_checked` | Record the date of the crawl. |
| `confidence` | Use "confirmed" when the page was read directly, and "needs review" otherwise. |

When the page that describes a program and the page where a parent signs up are different, keep both. The site shows "Details" for the `source_url` and "Sign up" for the `signup_url`.

A program with no dates still gets recorded. It goes in the site's "Not posted yet" list with one sentence on what is known, so that the next crawl knows to look again.

### 2.1 What the site needs from every listing

The site has features that only work when the crawl fills in certain fields. Fill these in for every listing, on every crawl. The names below are the ones used in `data/events.json`.

| Site feature | What the crawl must record |
| --- | --- |
| Grade filter, and the grade calendars people subscribe to | `gmin` and `gmax`, as numbers. Pre-K is -1 and kindergarten is 0. Turn ages into grades when the page gives only ages. Leave both out only when the page gives no age or grade at all. |
| Topic filter, the topic calendars, and the small drawing on each tile | `tags`. Use only these: Academics, Arts, Financial aid, Free, Homeschool, Music and dance, School-day care, Sports and outdoors, STEM, Test prep and college, YES scholarship. Give every program at least one subject tag. |
| Month view | `start` for every listing, and `end` for camps and no-school days, so that each day they cover is filled in. A club shows on the day it starts. |
| "Sign-ups opening soon" strip, and the two sign-up buttons | A separate listing with `cat` set to `registration` for each sign-up date, with `at` when the page gives an hour. Set `reg` on each one: `opens` for the day registration or a lottery opens, `closes` for a deadline or the day a lottery closes, and `other` for anything else, such as the day placement emails go out. The build fails when `reg` is missing. |
| "Sign up" button | `signup_url`, when sign-up happens on a different page from the description. |
| One22 ribbon | `yes`, and the "YES scholarship" tag. See section 4.12. |
| Gold "Financial aid" ribbon | `aid`, `aid_url` and the "Financial aid" tag. See section 4.13. |
| One listing per section | A separate listing for each meeting time of a course, with the time in the title. |

| Search pages | Every listing gets its own page at `/kids/p/<id>/`, every provider gets one at `/kids/org/<name>/`, and every topic gets one at `/kids/topic/<topic>/`. The build writes them, along with `sitemap.xml`. The crawl must keep each `id` the same from one crawl to the next, because the `id` is the page's address. |

Three more things keep these features honest.

- **The list of topics lives in two places.** It is in the Topic menu in `template.html` and in `TOPICS` in `build.py`. Change both together, or the subscribe button will point at a calendar that does not exist.
- **The drawing comes from the title and the tags.** The rules are in `picKey` in `template.html`. When a new kind of program shows up, such as swimming, gymnastics or horses, add a drawing and a rule for it during the same crawl. Draw it from scratch. Never copy a picture or a logo from a provider's site. A provider's own logo or photo goes on a tile only when the provider has sent it and said the calendar may use it.
- **After the build, spot-check the features.** Open the page, pick a grade and a topic, and confirm that the list, the month view and the subscribe link agree.

- **Opening dates come first.** The owner decided on November 28, 2026 that most families care about the day sign-up opens, not the day it closes. The site shows openings by default. Deadlines sit behind their own "Sign-up deadlines" button and their own calendar, and the grade and topic calendars leave them out. Always record the opening date when a page gives one. Start each title with the action, such as "Registration opens for", "Lottery closes for" or "Registration deadline for", so the kind is plain to a reader.

### 2.2 Rules for search engines

The site is built so that Google can read every listing. These rules keep that working.

- **Never change the `id` of a listing that is still running.** Google has saved that address. A changed `id` makes a dead link. When a new session starts, give it a new `id` and leave the old one alone until it ends.
- **Write titles the way a parent would search.** Use the program's real name, and add what it is when the name does not say. "Rockchuck Racers" is fine as a title, but the note should say that it is a ski program.
- **Spell the provider's name the same way every time.** The provider page is built from the name. "JH Ski Club" and "Jackson Hole Ski and Snowboard Club" would make two pages.
- **Fill in the location.** Google only shows an event in its event listings when the event has a place. Write the building and the street address when the page gives them.
- **Write each note in complete, plain sentences.** The note appears on the program's page, and the first sentences on a page become the search result.
- **Set `checked` in `data/events.json` to the date of the crawl.** The sitemap tells Google that every page changed on that date.
- **Do not copy a provider's description.** Write the facts in new words. Google ranks copied text lower, and the words belong to the provider.
- **After each crawl, look at Google Search Console** if the owner has set it up. Fix any page it reports as an error.

### 2.3 Keep these directions current

Every time the site gains a feature, ask what the crawl has to collect or check to keep that feature working, and write it into this file in the same sitting. Do the same when the owner corrects a listing: turn the correction into a rule here, so the next crawl does not repeat the mistake.

## 3. Two kinds of pages

Some pages load with a plain HTTP fetch. Others are JavaScript apps that return an empty shell unless a real browser renders them.

**These sources need a headless browser, such as Playwright:**

- Peachjar (`my.peachjar.com`)
- The Expanded Learning Collective directory (`expandedlearningjh.org/programs`)
- The Parks and Rec CivicRec catalog (`secure.rec1.com`)
- The JH Indoor DaySmart portal

**Almost everything else on the list loaded with a plain fetch.** One exception is the Teton County Library events page (`tclib.org/events`). Its robots file refuses automated readers, so a person has to read it.

## 4. Directions by source

### 4.1 Radical Minds Academy and Teton Tutors

Read these pages first.

- `https://www.radicalmindsacademy.org/after-school-winter`
- `https://www.radicalmindsacademy.org/after-school-spring`
- `https://www.radicalmindsacademy.org/after-school-fall`
- `https://www.radicalmindsacademy.org/daytime-clubs`
- The Teton Tutors site. The address in the Sheet is a guess and needs to be confirmed.

Sign-ups for both run through Teachworks.

### 4.2 Peachjar flyer board

Teton County School District sends families to Peachjar for community flyers. This is the best single source, because providers post there on their own.

1. Open `https://my.peachjar.com/jar?audienceId=3742&tab=school&districtId=3742&audienceType=district` in a headless browser.
2. Wait until flyer cards appear. The page shows gray placeholder cards while it loads.
3. Scroll to the bottom. Repeat until no new cards load. The board held 11 flyers on November 27, 2026.
4. Collect every link that matches `/district/3742/flyer/{id}`. The number at the end is the flyer ID.
5. Open each flyer at `https://my.peachjar.com/district/3742/flyer/{id}`.
6. Wait until the page title changes from "Peachjar" to the flyer's name, or until the words "Slide 1 of" appear. The page is not ready before that.
7. Read the text block that starts with "Text Found On Flyer." Peachjar has already converted most flyer images to text. The block appears twice in the page for the same slide, so read it once. Some flyers have no text block at all. The MusicLand flyer was one. For those, read the flyer image itself.
8. Use slide 1 only. Slide 2 is usually the same flyer in Spanish.
9. Read the links on the slide. They are labeled "Link to learn-more," "Link to email," "Link to call" or "Link to order." Use the "learn-more" link as the `signup_url` when there is one.
10. Read the organization from the line that starts with "by," and read the posted date and the age range below the title.
11. Save the flyer ID so that the same flyer is not added twice on the next crawl.
12. Check the flyer against the provider's own site. The cooking class flyer gave ages 7 to 12 and 3:30 to 5:00, and the provider's site gave grades 2 to 7 and 3:00 to 6:00. When they disagree, record both and mark the listing "needs review."

The flyer IDs on the board on November 27, 2026 were 3140850, 3140663, 3133544, 3132950, 3141173, 3139644, 3130373, 3129342, 3138513 and 3128619, plus one for a Screenagers film screening. The kids' programs were 3129342 (Art Association), 3141173 (MusicLand), 3130373 (Teton Literacy Center), 3138513 (cooking classes) and 3132950 (snowboard collective).

A flyer is often the only place a provider posts its full schedule. The Art Association's winter flyer listed 17 classes with days, times and prices, and the Art Association's own youth page listed none of them.

Then filter. Only five of the 11 flyers were kids' programs. Skip job postings, surveys, fundraisers, study-abroad ads and one-time parent events. Keep a flyer when it has a kids' age or grade range and a recurring schedule or a session date range.

A cookie notice covers the bottom of the page. It does not block reading, so leave it alone.

### 4.3 Expanded Learning Collective directory

1. Open `https://www.expandedlearningjh.org/programs` in a headless browser and wait for the words "See More" to appear. The address redirects to `/en/programs`.
2. Each page shows 10 programs. Read the provider, title, age range, session dates, days and cost from each card.
3. Click through the numbered pages at the bottom. The directory showed 59 programs on six pages.
4. Each card has a "See More" button. It opens the program's own page at `/en/programs/{id}`. That page adds the location, a description and a "Register" link, which is the provider's real sign-up address. Use that link as the `signup_url`. For example, program 5312 is the Axis Gymnastics After School Gym Jam, and its Register link goes to a Jackrabbit class portal.
5. Check every card's dates against today's date. On November 27, 2026 the directory still showed fall Kids Club sessions that end in mid-December, next to winter classes that start in January. Skip a card whose session has ended, and skip a card with no dates unless the provider's own site confirms it.
6. Compare the directory with the provider's own flyer or page. The directory listed some Art Association classes with a different grade range than the flyer did.

The first crawl read all 59 programs on all six pages. They came from seven providers: the Art Association, Axis Gymnastics, Parks and Rec, Teton Music School, Teton Raptor Center, Elevate Math Wyoming and Coombs Outdoors.

The directory was the only place that listed Teton Music School's group classes with session dates and prices. The school's own site names the classes but gives no dates. Cards do not show class times, so a listing built from the directory should say so.

Some cards carry bad or old dates. One Teton Music School fall card ended in December 2027, which is a typo. Both Elevate Math cards were from early 2026, and the Coombs card was from summer 2026.

Only seven providers post here, so treat this as a cross-check and not as the main source. It is still the best place to find a provider's sign-up portal address.

### 4.4 Teton County/Jackson Parks and Recreation

The program pages on `tetoncountywy.gov` load with a plain fetch. They give the session dates and the exact day and time that registration opens. Read these pages for dates.

- Youth Programs hub: `https://tetoncountywy.gov/1420/Youth-Programs`
- Kids Club: `https://tetoncountywy.gov/2764/Kids-Club`. Sign-up is a 24-hour lottery.
- Climbing Club: `https://tetoncountywy.gov/2832/Climbing-Club`. Sign-up is first-come. The page gave 8:00 AM as the opening time for the winter and spring 2027 sessions, so read the time from the page each session.
- No School Adventure Days: `https://tetoncountywy.gov/2816/No-School-Adventure-Days`
- Youth Sports: `https://tetoncountywy.gov/1402/Youth-Sports`

Every sign-up happens in one portal: `https://secure.rec1.com/WY/teton-county-wy/catalog`. Use that as the `signup_url`.

Read the portal too, because it holds details the county pages leave out. Open it in a headless browser and click a tab, such as "Youth Enrichment," "Camp Jackson," "Sports," "Aquatics" or "Rock Climbing." Each tab lists its programs with a description and a price, and no sign-in is needed to read them. On November 27, 2026 the Youth Enrichment tab gave the Kids Club lottery date (December 7), the grades (K-5), the daily price, the pick-up times and the no-club days. It also gave the hours, grades and price for No School Adventure Days. None of that was on the county pages. The other youth tabs were read the same day and held nothing new. Camp Jackson had only forms, with no 2027 weeks. Sports had only adult leagues. Aquatics showed private swim lessons from the past summer and no winter group lessons, plus an email list that announces new sessions. Rock Climbing had belay workshops for ages 14 and up, and the winter Climbing Club was not listed yet because its registration opens December 14. A program appears in the portal only close to its registration date, so check the tabs again after each date on the county pages.

A tab shows one line per program. Click a program's name to open its table of sessions, which gives each session's days, dates, times and whether registration is open. A category called "Pre-K Afterschool Programs" showed in the Youth Enrichment filter but listed no programs.

### 4.5 Teton Literacy Center

Watch `https://www.tetonliteracy.org/afterschool-clubs.html`. The center posts a new Jotform for every session, so a saved form address goes stale within a few months. Follow the link from the page each time.

All programs are free and filled by lottery. Record the application window and the notification date.

The page links two forms. One is for grades K-5. The other covers the middle school SPARK clubs and the high school groups. Read both. The forms sometimes contradict themselves, so put any conflict in the listing's note and tell parents to confirm.

### 4.6 Jackson Hole Children's Museum

Read `https://www.jhchildrensmuseum.org/afterschool-program`. Sign-up is a lottery through a Google Form that changes each session.

Do not use `https://www.jhchildrensmuseum.org/afterschool`. That page still shows 2024 dates.

The page gives the lottery's opening date, closing date, results date and registration deadline. Record the opening and closing dates as their own sign-up listings.

### 4.7 Center for the Arts

Read `https://www.jhcenterforthearts.org/resident-youth-classes-camps/` each season. It links out to the Art Association, Dancers' Workshop, MusicLand and Teton Music School. Follow each link and read the provider's own page for details.

### 4.8 Teton County School District

- Activities for the middle school and the high school: `https://www.tcsd.org/departments/activities`
- Registration runs through Register My Athlete.
- The middle school posts its after-school activity list as a Google Doc each year. Find the current link from the school's site.

### 4.9 Astoria Hot Springs Park

Read `https://astoriahotspringspark.org/astoria-park/programming/swimming-lessons/`. Swim lessons there are for ages 6 months to 4.5 years. Days and times change each session, so read the page fresh each time. The page announces the next session before sign-up opens, so record it as "coming soon" until a booking link appears.

### 4.10 Jackson Hole Ski and Snowboard Club

The Alpine, Nordic and Freeride hub pages list program names only. The Freeride page says registration closed on November 15, so skip those teams until next season. The details are on each program's own page, such as `https://jhskiclub.org/programs/development-team`. Open each program page for the grades, practice days, season dates, fee and the "Register Now" link. Two program pages gave different dates for the same race, so check dates across pages before publishing one.

### 4.11 Jackson Hole Youth Basketball

Read `https://www.jhyb.org/clinics`. It lists each clinic's grades, days, times, gym, cost and registration deadline. The Parks and Rec basketball page lags a season behind, so use the JHYB page.

### 4.12 One22 Youth Enrichment Scholarships

Read `https://one22jh.org/get-help/youth-enrichment-scholarships/` on every crawl. The page has a table of every YES partner, with a column for each season: fall, winter, spring, summer classes and summer camps. A program takes YES scholarships if its provider is in that table. Set the listing's `yes` field to true, and the site shows "Takes YES scholarships."

One22 lists no deadlines of its own and tells families to ask each organization. Families file one application per child per year.

On November 27, 2026 the table had 31 partners. These were on the calendar: the Art Association, Dancers' Workshop, MusicLand, Teton Music School, the Ski and Snowboard Club, Youth Basketball, Lacrosse, Parks and Rec, the Children's Museum and Teton Science Schools. Teton Tutors is in the table, but Radical Minds Academy is not listed by name, so RadAcad listings are not marked until One22 confirms they are covered.

These partners are not in `sources.csv` yet and need a row each: Ascend Academics, Jackson Grizzlies Softball, One.Soccer Schools, Wilderness Adventures Base Camp and Camp New Fork, Sail JH, and Taekwondo with John Kidwell.

The partner table is also a good check on a provider's real web address. It was reported to give tetontutors.org, axisgymnastics.com, jacksonholekayakclub.org and mountainbiketetons.org. One22 has two more pages to read, one for extracurricular options and one for summer camp scholarships.

### 4.13 Providers' own financial aid

Some providers give their own scholarships or reduced fees, apart from One22. When a provider's own page or sign-up form says so in plain words, set the listing's `aid` field to true and add the "Financial aid" tag. If the provider has a page for it, put that address in `aid_url`. The site then shows a gold "Financial aid" ribbon.

Do not set `aid` from a directory, a news story or a flyer. A provider that only points families to One22 gets the YES ribbon and not this one.

On November 28, 2026 these providers were marked: Radical Minds Academy (through the RadAcad Foundation, radacadfoundation.org), Youth Basketball, MusicLand and Teton Music School. Parks and Rec and Jackson Hole Mountain Resort say nothing about aid on their program pages. The Art Association, Dancers' Workshop, the Children's Museum and the Lacrosse Club still need a check.

The Ski and Snowboard Club needs care. Its scholarship page is `https://jhskiclub.org/node/24144`. The older address, `/need-based-scholarships`, shows 2024 dates. The club's own fund is only for high school athletes, athletes who attend school outside Teton County, and a few competition teams. Students in grade 8 and younger who live in Teton County go through One22. So a club listing for grade 8 and younger gets the One22 ribbon only, and a high school or competition team listing gets the gold ribbon with that page as `aid_url`.

**Read who the aid is for.** A provider can have a scholarship fund that does not cover every program. Give a listing the gold ribbon only when the fund covers the ages in that listing. Open the `aid_url` on every crawl and make sure it loads and shows current dates.

The owner confirmed this on November 28, 2026: Teton Tutors takes YES scholarships, so a listing whose provider is Teton Tutors gets the One22 ribbon. Radical Minds Academy does not take YES scholarships. Its aid comes from the RadAcad Foundation, so its listings get the gold "Financial aid" ribbon only.

### 4.14 Everything else

Work through the remaining rows in `sources.csv` with a plain fetch. For each one, read the page, find the current session, and follow the sign-up link.

## 5. Rules that came out of the manual pass

- **Check the year on every page.** Several organizations leave old session pages up. A page that shows last season's dates should be marked "needs review," not published.
- **Follow parent pages, not saved forms.** Teton Literacy Center, the Children's Museum, the Stingrays swim team and Snow King all post a new form or listing every season.
- **Flag dates that do not make sense.** One flyer printed a deadline a full year in the future. A deadline that falls after the program starts, or more than nine months out, should go to a person for review.
- **Record how sign-up works.** Lotteries, first-come releases at a set hour, and "email us first" are common here. A parent needs to know which one applies.
- **Never submit a form.** The crawler reads pages and follows links. It does not fill in or send anything.
- **Keep the source link on every listing.** A parent should be able to check the original page.
- **List each section as its own program.** When a course is offered at two times, such as a morning and an evening section, those are two sections of one course. Make one listing for each section, and put the section's time in the title. Do not merge them into one listing, and do not describe them as meeting in different places unless the page says so in plain words.
- **Check scholarships on every crawl, for every provider.** Look for two things. First, check whether the provider is in One22's YES partner table (section 4.12). Second, read the provider's own program page, its sign-up form, and any page called scholarships, financial aid or tuition assistance, and check whether the provider gives aid of its own (section 4.13). Record both answers for each listing. Remove a ribbon when the page that supported it no longer says so.
- **Do not guess a date from a pattern.** A page that says "second Tuesdays" or "six-week sessions" without dates goes in the "Not posted yet" list.
- **Skip programs whose sign-up has closed.** Travel teams that already held tryouts and seasons that are under way with registration closed do not help a parent.
- **Crawl gently.** Once a week is enough for most sources. Peachjar and the Parks and Rec pages are worth a check twice a week in August, November and March, when sessions open.
- **Check each site's terms and robots file before automating it.** This matters most for Peachjar, the CivicRec portal and Active.com, which are commercial platforms. If a site forbids automated access, read it by hand or ask the provider for the information.

## 6. Sign-up systems seen

Knowing the system helps the crawler recognize a sign-up link.

| System | Used by |
| --- | --- |
| CivicRec (`secure.rec1.com`) | Parks and Rec |
| Jotform | Teton Literacy Center, Teton Music School |
| Jackrabbit Class | Axis Gymnastics |
| SkiClubPro | Jackson Hole Ski and Snowboard Club |
| Google Forms | Children's Museum, Teton Youth and Family Services |
| Teachworks | Radical Minds Academy, Teton Tutors |
| Active.com | Skating Club, Stingrays swim team |
| DaySmart | JH Indoor |
| SportsEngine | Jackson Elite Volleyball, Youth Basketball |
| ZSuite | Teton County 4-H |
| Register My Athlete | TCSD activities |
| USTA | Community tennis |

## 7. Known gaps

These need a person to fill in.

- No website was found for JH RoboBroncs, Mountain Bike the Tetons Sprockids, Wyoming Karate Club, the local Scout troops, the Presbyterian Church after-school program or the Jackson Hole Jewish Community.
- Axis Gymnastics uses the email domain `axisgymnastics.com`, and Girls Actively Participating uses `gapjh.org`. Those are probably their real sites. Both still need to be opened and confirmed. The GAP page showed fall 2025-26.
- Jackson Hole MMA does offer kids' classes. The details are at `https://jacksonholemma.com/classes/kids-classes/`, which has not been read.
- The TCSD after-school page still links to the old Peachjar address. The working address is the one in section 4.2.
- The It Takes a Valley calendar is an embedded Google Calendar that does not load with a plain fetch.
- The addresses for Teton Tutors, the Jackson Hole Kayak Club and the community tennis association were inferred and not confirmed.
- Rows marked "Linked only" in the Sheet were linked from another page but never opened. The first crawl should open each one and find its actual sign-up page.
- Pages that showed an old season on November 27, 2026 and need a person to call or recheck: the Skating Club (2024-25), Teton County 4-H (2025-26), Jackson Hole Classical Academy clubs (no year), Youth Soccer (fall 2026) and Youth Baseball (no year).
- Pages that describe programs without any dates: Coombs Outdoors, JH Indoor, Parks and Rec swim lessons, Parks and Rec kayak sessions, the Center for the Arts classes calendar, Teton Youth and Family Services, Wyoming Stargazing and Snow King.
- Pages that showed only spring or summer 2026: Parks and Rec softball and tennis, and Riot Act.
- The JH Indoor DaySmart portal has not been opened. It sits behind a member sign-in.
- Jackson Hole Lacrosse posts each season on its own page under `/programs/`, such as `/programs/winter-indoor/`. The register page lists no dates.
- Girls Actively Participating signs families up through Sawyer, and its own pages post no sessions.
- Active.com's Jackson page showed only events in Driggs, so search it by provider name.
- History Jackson Hole posts family events, such as an Old Time Family Christmas on December 19, 2026. They belong on a general events calendar, not the kids' programs list.
- Summer camps were not searched for directly. Most providers on the list also run camps, so a second pass in February should look for camp pages.
