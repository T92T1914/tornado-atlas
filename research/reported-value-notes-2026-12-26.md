# Notes after reported values: Joplin, Blackwell, Udall and Moore, December 26, 2026

A dossier row gives the time and the place its source reports, most often in a
field named `reported`. [The sort of December 25, 2026](reported-value-notes-2026-12-25.md)
moved the museum's own notes out of the values that held a semicolon. It left
values where the museum's note was a second sentence. This record sorts the 16 of
them in the Joplin dossier, the 5 in the Blackwell dossier, the one in the Udall
dossier and the 2 in the Moore dossier. It also takes two phrases that end a
value, `associated by the source caption` in two Joplin rows and
`as described by NWS` in one Moore row.

The dossier versions reviewed on December 27, 2026 UTC move each note into the
`basis` note beside its value. The rule is the older one. A value is cut and
never rewritten, and it keeps the bytes it had up to the note. The basis note
keeps its words and gains the note in plain words, most often after a sentence
that says what the source gives. One Moore basis note is also reworded in the
same step.

The end of a sentence can be part of a place, such as `north side`. The rule
therefore lists the two phrases that may move in full. The sentence in the basis
note repeats their words in order.

`tests/test_joplin_blackwell_words.py` holds every value and every basis note
quoted here to the dossier version that made the move. No test reads a source.

## Joplin

### `intake-nws-siren-cessation-2011`: place

Dossier `joplin-2011`, observation `intake-nws-siren-cessation-2011`, field `place`.

Source: <https://www.weather.gov/media/publications/assessments/Joplin_tornado.pdf>, Section 2b, printed page 5.

The source gives

> Once the decision is made to activate sirens, they are sounded in one 3-minute burst and then shut off.

The string before

> Joplin, Missouri. Historical siren policy described in the July 2011 assessment.

The value now

> Joplin, Missouri.

The basis note before

> Historical policy and interview scope only. No individual, camera or event location is registered.

The basis note now

> Historical policy and interview scope only. No individual, camera or event location is registered. The July 2011 assessment describes the siren policy of Joplin at that time.

The paragraph before it gives the sounding of sirens as community policy in
Joplin. The city is the place. The rest of the value said what the report
describes.

### `intake-nws-local-siren-warning-distinction-2011`: place

Dossier `joplin-2011`, observation `intake-nws-local-siren-warning-distinction-2011`, field `place`.

Source: <https://www.weather.gov/media/publications/assessments/Joplin_tornado.pdf>, Section 3, printed page 13.

The source gives

> For Joplin specifically, sirens were activated twice, based on reports rather than NWS warnings.

The string before

> Joplin, Missouri. Historical warning context only.

The value now

> Joplin, Missouri.

The basis note before

> Named historical warning context only. No individual alert receiver, camera or event location is registered.

The basis note now

> Named historical warning context only. No individual alert receiver, camera or event location is registered. The assessment describes the siren activations in the city and the tornado warnings issued for parts of Jasper County.

The city is the place. The rest of the value said how the museum uses it.

### `nist-freeman-service-continuity`: event time

Dossier `joplin-2011`, observation `nist-freeman-service-continuity`, field `time/event`.

Source: <https://www.govinfo.gov/content/pkg/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec/pdf/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec.pdf#page=286>, Section 3.4.2, printed pages 228 and 230.

The source gives

> by May 23, 2011, a day after the tornado, Freeman Health System in Joplin was connected to an alternate electrical feeder line

The string before

> May 22 and by May 23, 2011, as reported by NIST. No hourly or UTC alignment.

The value now

> May 22 and by May 23, 2011, as reported by NIST.

The basis note now

> The report gives the two days. No alignment to an hour or to UTC is made.

Both days stand in the report. The remark on alignment is the museum’s.

### `nist-sjrmc-internal-services`: event time

Dossier `joplin-2011`, observation `nist-sjrmc-internal-services`, field `time/event`.

Source: <https://www.govinfo.gov/content/pkg/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec/pdf/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec.pdf#page=286>, Section 3.4.2, printed page 228.

The source gives

> Both facilities were affected, but to different degrees, by the May 22, 2011, Joplin tornado.

The string before

> Following the May 22, 2011 tornado. Individual failures have no registered impact time.

The value now

> Following the May 22, 2011 tornado.

The basis note now

> The report attributes the damage to the tornado. No time is established for any individual failure.

The report dates the damage by the tornado and gives no time for any single
failure.

### `nist-joplin-utility-restoration`: event time

Dossier `joplin-2011`, observation `nist-joplin-utility-restoration`, field `time/event`.

Source: <https://www.govinfo.gov/content/pkg/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec/pdf/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec.pdf#page=286>, Table 3-7, printed page 225.

The source gives

> May 23 11am 18,000

> May 31 5pm NR

The string before

> May 22 through May 31, 2011. Table date and time strings remain source labels without a supplied timezone.

The value now

> May 22 through May 31, 2011.

The basis note now

> The table gives a date for each entry and an hour for all but the first, which reads late afternoon. These remain labels of the source, which supplies no time zone.

The first entry is for the late afternoon of May 22. The two columns are headed
Date and Time, and the table states no time zone.

### `nist-sjrmc-temporary-care`: event time

Dossier `joplin-2011`, observation `nist-sjrmc-temporary-care`, field `time/event`.

Source: <https://www.govinfo.gov/content/pkg/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec/pdf/GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec.pdf#page=286>, Section 3.4.2, printed page 228.

The source gives

> SJRMC immediately set up a triage area and, within a week, a 60–bed temporary field hospital

The string before

> Within a week after May 22, 2011, as reported by NIST. No exact first-opening date or UTC alignment.

The value now

> Within a week after May 22, 2011, as reported by NIST.

The basis note now

> The report says that the field hospital was set up within a week. No exact opening date or UTC alignment is established.

The week stands in the report. The remark on the opening date is the museum’s.

### `usace-joplin-housing-arrival` and `usace-joplin-temporary-housing`: event time

Dossier `joplin-2011`, observation `usace-joplin-housing-arrival`, field `time/event`.

Dossier `joplin-2011`, media item `usace-joplin-temporary-housing`, field `time/event`.

Source: <https://commons.wikimedia.org/wiki/File:First_FEMA_modular_homes_arrive_in_Joplin_(5967939747).jpg>, the description of the file.

The source gives

> rolls through the gates of the Officer Jeff Taylor Memorial Acres temporary housing site here at 8:39 a.m. July 23.

The string before

> July 23, 2011 at 8:39 a.m., attributed arrival caption. Timezone and clock accuracy unverified.

The value now

> July 23, 2011 at 8:39 a.m., attributed arrival caption.

The basis note now

> The caption gives the day and the time, and the date field of the page gives the year. The time zone and the accuracy of the clock are unverified.

The caption prints no year. The date of the file gives it.

### `usace-joplin-housing-arrival` and `usace-joplin-temporary-housing`: capture time

Dossier `joplin-2011`, observation `usace-joplin-housing-arrival`, field `time/capture`.

Dossier `joplin-2011`, media item `usace-joplin-temporary-housing`, field `time/capture`.

Source: <https://commons.wikimedia.org/wiki/File:First_FEMA_modular_homes_arrive_in_Joplin_(5967939747).jpg>, the metadata of the file.

The source gives

> 10:24, 23 July 2011

> DateTimeOriginal subseconds 10

The string before

> July 23, 2011 at 10:24:01, original camera metadata with subseconds 10. Clock and timezone unverified.

The value now

> July 23, 2011 at 10:24:01, original camera metadata with subseconds 10.

The basis note now

> The metadata of the photograph gives the time. The clock and its time zone are unverified.

The page prints the minute. The metadata the site gives through its interface
holds `2011:07:23 10:24:01`.

### `usace-joplin-housing-arrival` and `usace-joplin-temporary-housing`: publication time

Dossier `joplin-2011`, observation `usace-joplin-housing-arrival`, field `time/publication`.

Dossier `joplin-2011`, media item `usace-joplin-temporary-housing`, field `time/publication`.

Source: <https://commons.wikimedia.org/wiki/File:First_FEMA_modular_homes_arrive_in_Joplin_(5967939747).jpg>, the file history.

The source gives

> 17:57, 4 September 2018

The string before

> September 4, 2018 at 17:57, Commons upload display label. Original Flickr publication not independently inspected.

The value now

> September 4, 2018 at 17:57, Commons upload display label.

The basis note now

> The page shows this time for the upload. The original publication on Flickr was not independently inspected.

The page gives this as the time of the upload.

### `usace-joplin-debris-quality-assurance` and `usace-joplin-debris-coordination`: event time

Dossier `joplin-2011`, observation `usace-joplin-debris-quality-assurance`, field `time/event`.

Dossier `joplin-2011`, media item `usace-joplin-debris-coordination`, field `time/event`.

Source: <https://www.dvidshub.net/image/423630/removing-joplin-tornado-debris-july-4>, the caption.

The source gives

> a EF-5 tornado tore through Joplin, Mo., May 22.

The string before

> May 22, 2011 tornado, associated by the source caption

The value now

> May 22, 2011 tornado

The basis note before

> This photograph describes later recovery.

The basis note now

> This photograph describes later recovery. It is associated with the tornado by the source caption, and the date field of the page gives the year.

The caption prints no year. The item gives 07.04.2011 as its Date Taken. The
words after the comma say who makes the connection, so they belong in the basis
note.

### `usace-joplin-debris-quality-assurance` and `usace-joplin-debris-coordination`: capture time

Dossier `joplin-2011`, observation `usace-joplin-debris-quality-assurance`, field `time/capture`.

Dossier `joplin-2011`, media item `usace-joplin-debris-coordination`, field `time/capture`.

Source: <https://www.dvidshub.net/image/423630/removing-joplin-tornado-debris-july-4>, Image Info.

The source gives

> Date Taken: 07.04.2011

The string before

> July 4, 2011, labeled Date Taken by DVIDS. Capture time-of-day and timezone unestablished.

The value now

> July 4, 2011, labeled Date Taken by DVIDS.

The basis note now

> The page gives the date alone. The time of day and the time zone of the capture are unestablished.

The field holds a date and no hour.

### `usace-joplin-debris-quality-assurance` and `usace-joplin-debris-coordination`: publication time

Dossier `joplin-2011`, observation `usace-joplin-debris-quality-assurance`, field `time/publication`.

Dossier `joplin-2011`, media item `usace-joplin-debris-coordination`, field `time/publication`.

Source: <https://www.dvidshub.net/image/423630/removing-joplin-tornado-debris-july-4>, Image Info.

The source gives

> Date Posted: 07.04.2011 19:47

The string before

> July 4, 2011 at 19:47, labeled Date Posted by DVIDS. Posting timezone unestablished and separate from capture.

The value now

> July 4, 2011 at 19:47, labeled Date Posted by DVIDS.

The basis note now

> The page gives the date and the time of the posting, which is separate from the capture. The time zone is unestablished.

The field prints no time zone.

## Blackwell

### `intake-blackwell-database-lineage-sr209`: place

Dossier `blackwell-1955`, observation `intake-blackwell-database-lineage-sr209`, field `place`.

Source: <https://repository.library.noaa.gov/view/noaa/6487/noaa_6487_DS1.pdf#page=3>, the abstract, PDF page 3.

The source gives

> the official database of tornadoes from 1950 to 1995, for the county warning area (CWA) of the National Weather Service Weather Forecast Office (NWS WFO) in Norman, Oklahoma

The string before

> Norman forecast area. Methods for the historical listing linked by the Blackwell event page.

The value now

> Norman forecast area.

The basis note before

> Scope of the source methods only. No event, camera or subject location is registered.

The basis note now

> Scope of the source methods only. No event, camera or subject location is registered. The report gives the methods of the historical listing that the Blackwell event page links.

The report is a scan, so the words were read from the image of the page. The
area is the place. The rest of the value said what the report is used for.

### `blackwell-debris-directions`: place

Dossier `blackwell-1955`, observation `blackwell-debris-directions`, field `place`.

Source: <https://www.weather.gov/ict/udall_stormreport>, the section on Blackwell, Oklahoma.

The source gives

> trees to the west of the center of the path had been blown eastward, and those to the east had blown westward.

The string before

> Blackwell, west and east of the path as described by the report. Individual trees and buildings are not located.

The value now

> Blackwell, west and east of the path as described by the report.

The basis note before

> Qualitative source description only. No historical geometry or map coordinate is registered.

The basis note now

> Qualitative source description only. No historical geometry or map coordinate is registered. The report describes trees to the west and to the east of the center of the path. Individual trees and buildings are not located.

The report speaks of the center of the path. The value does not, and the basis
note names it.

### `interior-blackwell-electric-distribution-study`: event time

Dossier `blackwell-1955`, observation `interior-blackwell-electric-distribution-study`, field `time/event`.

Source: <https://www.govinfo.gov/content/pkg/GOVPUB-I-4777581ea2c4a034cd4eb4b914c8e576/pdf/GOVPUB-I-4777581ea2c4a034cd4eb4b914c8e576.pdf#page=166>, printed page 118.

The source gives

> As a result of the Blackwell, Okla., tornado, which occurred on May 25, 1955, FCDA requested and Southwestern Power Administration provided engineering services in a study

The string before

> After the May 25, 1955 tornado. The study date is not supplied.

The value now

> After the May 25, 1955 tornado.

The basis note now

> The report says that the study followed the tornado. It gives no date for the study.

The report gives the day of the tornado and none for the study.

### `nws-blackwell-warning1`: place

Dossier `blackwell-1955`, media item `nws-blackwell-warning1`, field `place`.

Source: <https://www.weather.gov/images/ict/wxstory/udall/warning1.jpg>, the typed message.

The source gives

> IN ADDITION TO SEVERE ADD AREA BLACKWELL TO WINFIELD AND EASTWARD.

The string before

> Blackwell to Winfield and eastward, explicitly named in the area extension. No coordinates or polygon are derived.

The value now

> Blackwell to Winfield and eastward, explicitly named in the area extension.

The basis note before

> Attributed document wording only, with no registered location, warning polygon or camera point.

The basis note now

> Attributed document wording only, with no registered location, warning polygon or camera point. The message adds this area to its warning. No coordinates are derived.

The page is an image, and the words were read from it.

### `nws-blackwell-warning2`: place

Dossier `blackwell-1955`, media item `nws-blackwell-warning2`, field `place`.

Source: <https://www.weather.gov/images/ict/wxstory/udall/warning2.jpg>, the typed forecast.

The source gives

> IN THE AREA OF DODGE CITY TO AMARILLO TEXAS TO WICHITA FALLS TEXAS TO ARDMORE OKLA TO WICHITA KANSAS TO DODGE CITY KANSAS

The string before

> A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita. This is attributed area wording, not a plotted warning polygon or explicit Blackwell receipt.

The value now

> A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita.

The basis note before

> Attributed document wording only, with no registered location, warning polygon or camera point.

The basis note now

> Attributed document wording only, with no registered location, warning polygon or camera point. The forecast describes its area by five cities. It does not show that it was received in Blackwell.

The page is an image, and the words were read from it. The Blackwell and Udall
dossiers hold this row in the same words.

## Udall

### `nws-blackwell-warning2`: place

Dossier `udall-1955`, media item `nws-blackwell-warning2`, field `place`.

Source: <https://www.weather.gov/images/ict/wxstory/udall/warning2.jpg>, the typed forecast.

The source gives

> IN THE AREA OF DODGE CITY TO AMARILLO TEXAS TO WICHITA FALLS TEXAS TO ARDMORE OKLA TO WICHITA KANSAS TO DODGE CITY KANSAS

The string before

> A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita. This is attributed area wording, not a plotted warning polygon or explicit Blackwell receipt.

The value now

> A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita.

The basis note before

> Attributed document wording only, with no registered location, warning polygon or camera point.

The basis note now

> Attributed document wording only, with no registered location, warning polygon or camera point. The forecast describes its area by five cities. It does not show that it was received in Blackwell.

The page is an image, and the words were read from it. The Blackwell and Udall
dossiers hold this row in the same words.

## Moore

### `moore-briarwood-survey`: place

Dossier `moore-2013`, media item `moore-briarwood-survey`, field `place`.

Source: <https://www.weather.gov/oun/events-20130520>, the caption under Damage Photos.

The source gives

> View of Briarwood Elementary School

The string before

> Briarwood Elementary School, attributed source caption. Baked-in coordinates and bearing remain image annotations only.

The value now

> Briarwood Elementary School, attributed source caption.

The basis note before

> Source caption, group attribution and inspected complete image. No camera registration.

The basis note now

> Source caption, group attribution and inspected complete image. No camera registration. The coordinates and the bearing printed in the image are annotations only.

The caption names the school. The date, the position and the bearing are printed
in the image itself.

### `moore-medical-center-survey`: place

Dossier `moore-2013`, media item `moore-medical-center-survey`, field `place`.

Source: <https://www.weather.gov/oun/events-20130520>, the caption under Damage Photos.

The source gives

> Looking ENE at background: Moore Medical Center

The string before

> Moore Medical Center in the background, looking ENE as reported by the caption. Camera position unregistered.

The value now

> Moore Medical Center in the background, looking ENE as reported by the caption.

The basis note before

> Source caption, group attribution and inspected complete image. No camera registration.

The basis note now

> Source caption, group attribution and inspected complete image. No camera registration. The caption gives the direction of the view. It does not give the position of the camera.

The caption gives a direction and what stands in the background.

### `moore-response-weather-support`: place

Dossier `moore-2013`, observation `moore-response-weather-support`, field `place`.

Source: <https://www.weather.gov/oun/events-20130520>, the section Decision Support.

The source gives

> quickly set up an Incident Command (IC) Post in the parking lot of the Warren Theater

> the Moore IC, which was then moved to the Fire Station on SW 19th

The string before

> Moore incident-command locations as described by NWS

The value now

> Moore incident-command locations

The basis note before

> Attributed source wording, with no surveyed point or camera registration. No surveyed station or camera point is recorded.

The basis note now

> Attributed source wording, with no surveyed point or camera position. The command post was set up in a parking lot and then moved to a fire station, as described by NWS.

The section names both places. The words cut off said whose account it is. The
basis note had said twice that no point was surveyed.

## Four basis notes reworded

Three Joplin notes and one Moore note that the older sort had written or joined
said one thing twice or gave no basis for the value. No reported value changed
with the three Joplin notes.

1. `barbe-joplin-temporary-care-phases`, event time. The note now says that the
   article prints the year with the date in May and leaves it out with the later
   ones. The value calls one of those years contextual and one inferred.
2. `mercy-joplin-temporary-care-phases`, event time. The note now says that the
   page of the provider lists the three openings under these dates.
3. `nasa-joplin-aster-may30`, place. Two sentences said that the image is not
   registered. One of them now says that no measurement is taken from visual
   resemblance, and the other that the image is not aligned to a map in Atlas.
4. `moore-response-weather-support`, place. Two sentences said that no station,
   point or camera position was surveyed. The first stays, with camera position
   in place of camera registration, and the note moved out of the value follows it.

The event times of the two rows on the photograph from DVIDS gain the words that associate the
photograph with the tornado, so their note gives a basis as well.

## An account corrected

The place of `blackwell-debris-directions` reads west and east of the path. The
report speaks of the center of the path, so the trees it describes may have stood
inside it. The basis note now names the center, and so does the account of the
row, which said "west of the Blackwell path". The value keeps its bytes.

## What stays open

1. Two places of the Udall dossier end in a phrase that says the place is not a
   registered location.
2. The places of three El Reno photographs end in the sentence "This is
   approximate camera context, not a surveyed pose, precise azimuth or tornado
   coordinate."
3. The place of `nist-joplin-radar-sequence` keeps its second sentence, "Source
   reports approximately 100 kilometers between radar and storm." NIST gives that
   distance.
4. Other qualifiers stay in their values, such as `attributed arrival caption`,
   `as reported by NIST`, `as described by the report` and
   `explicitly named in the area extension`.
5. The place of `nasa-joplin-aster-may30` still reads
   `Source-associated with Joplin, Missouri.`
6. The files `layers.json` of Joplin, Blackwell, Tuscaloosa, Udall and Moore still
   use the word registered in nine sentences, which the coverage page repeats. The
   pages of the events use it as well.

## Responses

Ten addresses were requested on December 26, 2026 at 23:59 UTC and answered with
status 200. The eleventh, the report by Speheger, answered with status 403. The
copy the Internet Archive took of the same address on January 9, 2025 has the
SHA-256 the dossier lists for the report, and it was read on December 27, 2026 at
00:05 UTC. The metadata of the photograph on Commons came from the interface of
the site at 00:09 UTC. The page of NWS Norman on the Moore tornado answered with
status 200 at 00:41 UTC the same day. Atlas hosts the two warning images. No
other response is kept in the repository.

| Address | Bytes | SHA-256 |
| --- | --- | --- |
| www.weather.gov/media/publications/assessments/Joplin_tornado.pdf | 2,061,144 | `38e97e54efaaa1853cff5018e0b5ae041e70fc822d0c6c9228258a636fc16962` |
| commons.wikimedia.org, the page of the photograph | 132,920 | `c5c0a0fc96d7cb2bae45fe12bc6b836837d11a8728bc850b50b611d41815236f` |
| commons.wikimedia.org, the metadata of the photograph | 4,176 | `30c2116164fc09867e9f43d79fec9a46978eb15c2d46723530cb38d6cf9ab5bf` |
| www.dvidshub.net/image/423630 | 70,729 | `d58788f9f4bc3dcb8c6faa83d62d465badd9e260e2d4cf8b3fe84924c7058010` |
| www.govinfo.gov, GOVPUB-C13-a0ac8adb5269166f1b1e230423cf79ec | 39,727,397 | `0b1c41b9134f74f2e4e600e68b27d3197598f5c42e88ea7c2ad6cc8e715cca78` |
| pmc.ncbi.nlm.nih.gov/articles/PMC6179717 | 101,055 | `364a9e686decdc7be97944bd61a5a966f4a448e19a541dad2e9e4ee219674367` |
| www.mercy.net/newsroom/mercy-hospital-joplin-quick-facts | 121,586 | `3b8eee96678639948909e9c11e22f4e590c3c33a90369daeb6a9174b797e133f` |
| repository.library.noaa.gov/view/noaa/6487, archived copy | 1,481,607 | `8dc6c897d29f18828649fbecaf0e43ea6ae933f9ebafe25cf53021545f6b0f37` |
| www.weather.gov/ict/udall_stormreport | 63,430 | `2d407241f85dbfbd4c9c2aebc322d11d52ce10320632cef5e2ce415ebeb5518d` |
| www.govinfo.gov, GOVPUB-I-4777581ea2c4a034cd4eb4b914c8e576 | 65,893,415 | `5a9ecfa9dbec58097aa2be7b7fb5a70dcc8b3fc7cf83b727971a659d5d461cdd` |
| www.weather.gov/oun/events-20130520 | 185,109 | `84e5fe009d314e304d98fc9b00939fcfa631e63c72b049255089a2c991671abf` |
| www.weather.gov/images/ict/wxstory/udall/warning1.jpg | 75,625 | `c62b7be89218b8307f5c0dd78d4e37781623ea01dcc2ec9cf589fc270fa9a065` |
| www.weather.gov/images/ict/wxstory/udall/warning2.jpg | 76,308 | `8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5` |
