"""Exact wording recast edges over dossier publications.

El Reno has nine of them, over its spaced publication. Joplin has seven,
Blackwell six, Udall five, Greensburg four, Moore four and Tuscaloosa two.
They are described after the El Reno ones. The El Reno
dossier keeps copies of the labels written around the values Nick Nolte
reported for his three photographs, and the timeline of the exhibit holds the
same labels. Six of those phrases were hyphenated compounds, and the first edge
admits the version that rewrote them. Three more sentences about his
permission and what he reported held the same kind of wording, and the second
edge admits the version that rewrote those. The third edge admits the version
that rewrote the rest of that kind around his photographs, with the summary and
three more records, and it is the first to name prose places outside the
reader prose keys. The fourth edge admits the version that rewrote the same
kind of wording in the rest of the dossier, with two reading route labels.
The fifth edge admits the version that rewrote the notes under a time, a
place and a transformation record, with the semicolons and compounds left in
locators, source revisions and review notes. It is the first to name held
notes and seed files, both described below. The sixth edge admits the version
that says in plain words what three sentences meant by registered, and it is
the first to name phrases that stand in the seed files alone. The seventh
edge admits a version that changes no sentence and names the new digest of
one input. The eighth admits a version that changes no sentence and lists one
entry of a shared file in place of the whole file. Both are described below.
The ninth edge admits the version that rewrites the reader notes which went
on using the word registered, and it is the first to name such an entry as a
seed file. Each edge admits its version only when every
changed string is its predecessor with the phrases that edge names replaced,
each as often as that edge counts, and nothing else changed. The edges of an
event are listed oldest first and peeled newest first.

Only strings under reader prose keys, or at the extra places an edge names,
may change. Capture, alignment and video times, places, statuses, the roles
of a row, identifiers, links and the provenance of the dossier keep their
exact bytes, apart from a reported place an edge corrects by name, which is
described at the end. An extra place can be a note inside a media review. The
third edge names one there, the role a related published photograph plays in the
record of where that photograph came from. The fourth names the scope and the
time conflict notes of that same record and the coverage and opening motion
review notes. Each named replacement keeps the digits of its phrase
in order and every held name. That guards the values. It cannot judge meaning,
so what each replacement says is read when the edge is reviewed, and the edge
then holds the version to those exact words. Nothing else may change apart
from the publication review, which has to name the recast, and the index
entry and the history have to extend the retained ones by exactly that step.
Every other edit and every later promotion still gets no allowance.

A time, a place and a transformation record also hold notes, and a visitor
reads those like any other dossier prose. An edge may name such a note under
its held key. It writes each place out in full and has to change every place
it names. A status, the roles of a row, the role of a place, a clock value, a
label or a value copied from a source and the recipe that records what was
done to a file stay out of reach of every phrase, whatever an edge names. A named
note has to hold prose and not a single value, and its replacement keeps the
digits and the names as any other does.

Some sentences of a dossier also stand in the exhibit seed files, where the
exhibit pages read them. An edge that rewrites one names each seed file with
its digest before and after, and the seed changes in the same step. A dossier
that lists a seed file as an input then names the new digest, which is the one
change to its provenance such an edge may make. While that edge is the newest
to touch a seed file, its tests hold the file to the new digest and show that
putting the old phrases back gives the old one.

A sentence of a seed file that the dossier does not repeat may change in the
same step. The edge names it with a count of 0, so no string of the dossier
may hold it, and it has to stand in a seed file the edge names. The seed files
of an event are held through all of its edges at once, newest first. A file
has the digest its newest edge pins. With the phrases of that edge put back it
has the digest the edge before pins, and so on down to the oldest edge that
names the file, so an edge stays held to its phrases after a later edge
changed the file again.

The archive builds its own view of El Reno, Joplin and Blackwell from one
configuration file, research/archive-dossiers.json, and each of those
dossiers listed the file as an input. When the file took three sentences in
the words the El Reno dossier had held since its fifth edge, the seventh edge
named the file as a seed file with both digests and named each sentence with
a count of 0. No sentence of the dossier changes in such a step. Apart from
the publication review, the digest of the input is all that moves.

That file holds one entry for each of the three events. While each dossier
listed the whole file, one changed note moved what all three listed. The
eighth El Reno edge, the third Blackwell edge and the second Joplin edge each
admit the version that lists the entry of its own event, under the name of
the file, a number sign and the event. Such an edge names no phrase. It gives
the file with the digest the dossier listed and the entry with the digest it
lists from then on. The file as the dossiers last listed it is retained under
tests/fixtures, and every edge that names the whole file is held to that copy,
so a later change to one entry disturbs none of them. A later edge that
rewrites a note of an entry names the entry as a seed file, and the text it is
held to is the canonical JSON the digest is taken from.

The Greensburg dossier is authored in its exhibit folder and was published
without a review of its own. Its edge rewrites the same kind of wording in its
creator bases, source notes and observations, and the version it admits is the
first reviewed one. An edge marked as a first review expects a predecessor
with no publication review and a successor that adds one of the usual shape.
Every other rule is the same. Any edge may also list names of its own event
that a replacement has to carry over.

The Udall edge rewrites the same kind of wording across its dossier, in the
summary and one rejected record alternative among other places. The Udall and
Blackwell dossiers hold the rows of the second 1955 forecast document word for
word, so the Blackwell edge rewrites the nine phrases the two share, where the
rows of its two bulletins hold them, and leaves the rest of that dossier for a
later edge.

The second Blackwell edge rewrites the rest of that dossier, in locators,
revisions, review notes, titles and one route label, and in fifteen notes
under a place, a time or a transformation record, with each place named. It
names research/archive-dossiers.json as a seed file with the digests of the
adapter step, because the dossier names the new digest from that version on.
The El Reno locator of that step enters with a count of 0. The second Udall
edge rewrites the four notes its first edge left, two of them in the row both
dossiers hold.

The first Joplin edge rewrites the same kind of wording across its dossier, with
the notes under a place, a time or a transformation record named place by
place. It names two seed files. One is the chronology of the exhibit. Four
phrases of the edge stand there as well, and two more are notes the dossier
does not repeat, which enter with a count of 0. The other is
research/archive-dossiers.json, with the digests of the adapter step, as in the
second Blackwell edge.

The Moore edge rewrites the same kind of wording across that dossier, with six
notes under a place, a time or a transformation record named place by place. It
follows the edge that added a citation to the dossier. No file the dossier lists
changed with it, so it names no seed file.

The next edge of Joplin, Blackwell, Greensburg, Moore and Udall rewrites the
notes that say why a source record belongs to the event, and nothing else. The
catalogue repeats those notes, so it was exported in the same step.

A value a source reports is sealed. In some rows the museum had written a note
of its own after such a value, in the same string. An edge can move that note
into the basis note beside the value. It names the place or the clock, the
value that stays, the note the value loses, the basis note as it was and the
sentence it gains. The value has to be the old string up to the note, byte for
byte, so no move rewrites what a source reports. The basis note keeps its
words and takes the sentence after them. A clock that held no basis note
begins one with it. The sentence holds no semicolon and keeps the digits and
the names of the note. Every row that holds the note at the named place moves
it, and the same edge rewrites no phrase of that value.

The edge after that one, for the same five dossiers, moves the notes that
stood after a reported place or time. Each string was sorted against its
source first, in research/reported-value-notes-2026-12-25.md. A clause the
source itself reports stayed in the value, with its semicolon where it had
one. The Greensburg edge also rewrites the basis note under the place of two
photographs, which held a semicolon. The other four name no phrase.

The fifth Joplin edge names no phrase either. The chronology of the Joplin
exhibit names one retained version of the dossier, and the warning replay reads
the radar item, its source, its creator and two observations with their source
from the version it names. The dossier lists that chronology as an input, so
the two name each other. The chronology first took the newest version there
was, and the dossier then took a version that changes no sentence and lists the
new digest of the file. A phrase has to keep its numbers and a digest cannot,
so the edge names each value that changed in the file under seed_values: the
file, the value before, the value now and its count. Such a value is the file,
the dossier digest or the file digest of a version in the history of the same
event, and it belongs to a seed file the same edge names. The rule puts each
one back with the phrases, so the file still has to equal its predecessor.

The fourth Greensburg edge rewrites the last project terms of that dossier and
corrects five reported places. Each of them gave the two counties of the event,
and the source of its row names one of them or neither. A recast cannot correct
a value, so the edge names each row under corrected_places: the row, the value
before, the value now, the basis note as it was and the sentence it gains. That
sentence keeps the value before and calls it the setting of the tornado, which
the museum supplies. The review of such a version has to say that it corrects a
reported place. This is the one way an edge changes a value a source reports.
research/corrected-places-2026-12-26.md quotes the source of every value now,
and tests/test_corrected_places.py holds the two together.

The first Tuscaloosa edge admits the version that rewrote the hyphenated
compounds, the semicolons and the project term of that dossier, and moves the
note out of five reported places. The second corrects four places the way the
Greensburg edge does. The value before was the museum's own view of the scene,
so the sentence calls it the setting of the view. Two words of that value said
only that the view goes with the source. The edge names them under setting_left,
and the sentence has to keep every other word in its order.
tests/test_tuscaloosa_corrected_places.py holds the four values to
research/corrected-places-tuscaloosa-2026-12-26.md.

The sixth Joplin edge, the sixth Blackwell edge and the fifth Udall edge take
the word registered out of the reader notes of those dossiers, apart from one
sentence on camera clocks that El Reno holds in the same words. They also move
the notes that stood as a second sentence after a reported value, and in two
Joplin rows a phrase after a comma. research/reported-value-notes-2026-12-26.md
sorts each value against its source. The Joplin edge names the chronology of
the warning replay, which took three of the phrases. The seventh Joplin edge is
the same step as the fifth. The chronology names the version of the sixth, and
the dossier lists the new digest of that file.

The fourth Moore edge takes the word out of the reader notes of the Moore
dossier and moves three notes. One of the three is the end of a sentence. The
basis note of that row is also reworded, because it said one thing twice.

Historical preservation tests read the predecessor this module returns. Current
source, media, rights and reading tests keep reading the current dossier.
"""
import copy
import functools
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASIS = 'Wording recast. '
# How the sentence begins that keeps the value a corrected place replaced.
SETTING = 'The museum supplies the setting of the tornado, '
# The same, where the value replaced was the museum's own view of the scene.
VIEW_SETTING = 'The museum supplies the setting of the view, '
# The configuration file three dossiers are built from, and the file as those dossiers last listed it whole.
CONFIGURATION = 'research/archive-dossiers.json'
WHOLE_CONFIGURATION = 'tests/fixtures/archive-dossiers-listed-whole.json'
# For each edge, oldest first: immutable predecessor and successor publications,
# both histories, both index identities and the reviewed candidate. Then the
# phrases: old wording, new wording and how many times the dossier held the old one.
RECAST_PROMOTIONS = {
    'el-reno-2013': ({
        'previous_file': 'archive/el-reno-2013-f36f10f672a9e2e0a999.json',
        'previous_wire': '2c32832275b12e084d4c31bc7610218776b362930fae3a070de93293c78c5752',
        'previous': 'f36f10f672a9e2e0a999262a0a461f7c5dbadebc89a39f1d6fa41bad7823eefe',
        'current_file': 'archive/el-reno-2013-ba698502f89d644549c0.json',
        'current_wire': '9611a840ffbd7dc5b6978d5f4687b3dedf2021168b65866d55401014ebd70876',
        'current': 'ba698502f89d644549c0d29453e7f6fcf50a9c6a186f7bfd350c68d06495ee71',
        'previous_history_file': 'archive/el-reno-2013-history-df96498eb66dcba0f8cc.json',
        'previous_history_wire': 'de0581d074f5b4a65490d32ce4fbd62f8b640381f2910228b86575ab356b6418',
        'history_file': 'archive/el-reno-2013-history-d615347619a312d61d16.json',
        'history_wire': '861472a1de0d05fa3ac177d263a541d07135e455132eaca846b5ab5b1b83351d',
        'previous_index_sha256': '5fc168fcd2820be85660ba62f8c50acb2ae35e561bc1402421497f62d713a640',
        'current_index_sha256': '124e2f18a2162e739d08b6d549fcd14e55f15457768e537978949fe3233732a4',
        'candidate_sha256': '4b97239f0f677d5866cd7af72844d685decbfec59b7d459573d0cdaa2e7b34a5',
        'strings': 25,
        'recasts': (
            ('Creator-reported label: ', 'Label reported by the creator: ', 6),
            ('The movie marks are creator-reported navigation guides.',
             'The movie marks are navigation guides reported by the creator.', 6),
            ('Still-label offsets of 0, 22 and 85 seconds and creator movie-guide offsets of 0, 21 and 86 seconds '
             'remain distinct.',
             'The still labels are offset by 0, 22 and 85 seconds and the movie guides of the creator by 0, 21 and '
             '86 seconds, and the two sets remain distinct.', 3),
            ('Used with Nick Nolte’s item-specific permission for unchanged copies of',
             'Used with Nick Nolte’s permission, specific to each item, for unchanged copies of', 7),
            ('exports from his roof-mounted GoPro recording.',
             'exports from the recording made by his GoPro mounted on the roof.', 6),
            ('He reports using the GPS-equipped Sony HDR-PJ710V recording as a time reference',
             'He reports using the GPS equipped Sony HDR-PJ710V recording as a time reference', 6),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-ba698502f89d644549c0.json',
        'previous_wire': '9611a840ffbd7dc5b6978d5f4687b3dedf2021168b65866d55401014ebd70876',
        'previous': 'ba698502f89d644549c0d29453e7f6fcf50a9c6a186f7bfd350c68d06495ee71',
        'current_file': 'archive/el-reno-2013-1f93dbc7a57c2f187b8d.json',
        'current_wire': '532eeeaf32075028a9944b6027eca4cc6f18109814346789d17aeb2dffc3a802',
        'current': '1f93dbc7a57c2f187b8d0ad84785eeba6f6b752d9b16fef3b4d7b3f728efa622',
        'previous_history_file': 'archive/el-reno-2013-history-d615347619a312d61d16.json',
        'previous_history_wire': '861472a1de0d05fa3ac177d263a541d07135e455132eaca846b5ab5b1b83351d',
        'history_file': 'archive/el-reno-2013-history-28bbbe0c211875dcc771.json',
        'history_wire': '8ac594d9977962c091968884597ff6a26c88e0cd6c2c75ebd5047581d4818b26',
        'previous_index_sha256': '124e2f18a2162e739d08b6d549fcd14e55f15457768e537978949fe3233732a4',
        'current_index_sha256': '499c2327c0dfe5b83e59843eb89cfae7553e471996f885b5cff9d412954f31f2',
        'candidate_sha256': '7a28939efdc7e6289100782dd7bd3278aad03ccc3d8079d5d232b46547dcdf94',
        'strings': 3,
        'recasts': (
            ('Creator attribution on the three unchanged published JPEGs and item-specific documentary permission '
             'reviewed October 15, 2026.',
             'Creator attribution on the three unchanged published JPEGs and documentary permission, specific to '
             'each item, reviewed October 15, 2026.', 1),
            ('The three full JPEGs have separate item-specific permission records; the Commons photograph keeps its '
             'separate license.',
             'The three full JPEGs have separate records of permission, specific to each item. The Commons '
             'photograph keeps its separate license.', 1),
            ('Creator-reported export, timing and approximate camera context reviewed separately.',
             'The export, timing and approximate camera context reported by the creator were reviewed separately.', 1),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-1f93dbc7a57c2f187b8d.json',
        'previous_wire': '532eeeaf32075028a9944b6027eca4cc6f18109814346789d17aeb2dffc3a802',
        'previous': '1f93dbc7a57c2f187b8d0ad84785eeba6f6b752d9b16fef3b4d7b3f728efa622',
        'current_file': 'archive/el-reno-2013-36f880d7c23e5aa90ca3.json',
        'current_wire': '87da53b9ef3c71ea654c7444d0668b4b8206d0f550e42513773a6e022acce695',
        'current': '36f880d7c23e5aa90ca33365f344fd116773f35d256b499a78bf069eefac64bc',
        'previous_history_file': 'archive/el-reno-2013-history-28bbbe0c211875dcc771.json',
        'previous_history_wire': '8ac594d9977962c091968884597ff6a26c88e0cd6c2c75ebd5047581d4818b26',
        'history_file': 'archive/el-reno-2013-history-d8f16d55b9486b164efd.json',
        'history_wire': '76d004265a94ce86d84b31c9da9a8af9337d01e9f9a5f73cd38e62cfc1004656',
        'previous_index_sha256': '499c2327c0dfe5b83e59843eb89cfae7553e471996f885b5cff9d412954f31f2',
        'current_index_sha256': '0bf995552cbcc5a465d693778404b6921b2e32668aba1f5b20e0171cb823cfb6',
        'candidate_sha256': '8f28a7fd47e2f88579c5076f818cd787efa241447979cbb2cd12d15c4a954068',
        'strings': 24,
        # The first edge to change prose outside the reader prose keys. It names each extra place, and a
        # star stands for a list position. Older edges name none and keep the reader prose keys alone.
        'prose_paths': (
            ('summary',),
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('media', '*', 'review', 'unreviewed'),
            ('media', '*', 'review', 'inspection'),
            ('media', '*', 'review', 'source_comparison', 'scene_features', '*'),
            ('media', '*', 'review', 'published_resource_provenance', 'role'),
        ),
        'recasts': (
            ('Original creator-linked public watch page and nearby timestamped link only.',
             'Original public watch page linked by the creator, and nearby timestamped link only.', 2),
            ('Individual camera and still-exposure assignment remain unknown.',
             'The camera and the exposure behind each still remain unknown.', 1),
            ('The Commons original-work description names Nick Nolte as author and copyright claimant. This '
             'attribution belongs to this photograph; no footage ownership or camera record is transferred.',
             'The Commons description records the photograph as original work and names Nick Nolte as author '
             'and copyright claimant. This attribution belongs to this photograph. No footage ownership or camera '
             'record is transferred.', 1),
            ('Commons description, original-work attribution, CC BY-SA 3.0 notice,',
             'Commons description, attribution as original work, CC BY-SA 3.0 notice,', 1),
            ('Selected source-page fields read October 12, 2026.',
             'Selected fields of the source page were read on October 12, 2026.', 1),
            ('Exact original bytes match the source SHA1; no source video was used.',
             'Exact original bytes match the source SHA1. No source video was used.', 1),
            ('Preserve Nick Nolte credit, source/license links and unchanged-image statement.',
             'Preserve Nick Nolte credit, source/license links and the statement that the image is unchanged.', 1),
            ('Compatible broad cloud arrangement and lightning-lit left region; publication processing and exact '
             'exposure remain unknown.',
             'Compatible broad cloud arrangement and left region lit by lightning. Publication processing and '
             'exact exposure remain unknown.', 2),
            ('Illumination differs from the lightning-lit published second still; exact exposure remains unknown.',
             'Illumination differs from the published second still, which is lit by lightning. Exact exposure '
             'remains unknown.', 2),
            ('Exact source exposure, original-camera assignment, absolute clock accuracy,',
             'Exact source exposure, assignment to the original camera, absolute clock accuracy,', 2),
            ('No camera-original or complete movie digest is claimed.',
             'No digest of the camera original or of the complete movie is claimed.', 1),
            ('The visible bottom mark reads 23:10Z; the exposure second',
             'The visible bottom mark reads 23:10Z. The exposure second', 4),
            ('The visible bottom mark reads 23:12Z; the exposure second',
             'The visible bottom mark reads 23:12Z. The exposure second', 2),
            ('The visible condensation, surveyed damage and radar-measured winds describe different aspects of the '
             'tornado.',
             'The visible condensation, the surveyed damage and the winds measured by radar describe different '
             'aspects of the tornado.', 1),
            ('toward a green-gray storm.',
             'toward a greenish gray storm.', 1),
            ('Related full-size first published photograph; not movie capture metadata',
             'Related first published photograph, full size, not movie capture metadata', 1),
            ('All 120 ordered source presentations inspected in 20 six-frame half-scale tiles, plus full-size '
             'endpoints; independent second reviewer repeated this coverage.',
             'All 120 ordered source presentations inspected in 20 tiles of six frames at half scale, plus the '
             'endpoints at full size. An independent second reviewer repeated this coverage.', 1),
            ('; encoded endpoints inspected.',
             '. Encoded endpoints inspected.', 1),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-36f880d7c23e5aa90ca3.json',
        'previous_wire': '87da53b9ef3c71ea654c7444d0668b4b8206d0f550e42513773a6e022acce695',
        'previous': '36f880d7c23e5aa90ca33365f344fd116773f35d256b499a78bf069eefac64bc',
        'current_file': 'archive/el-reno-2013-a8e2df981019736a0142.json',
        'current_wire': 'ebeb1c453e3701459aad5f63468707b004d34f094fa542bc5c11f5b2116c47b8',
        'current': 'a8e2df981019736a0142865325d1b3e11af30549f79ee26cf9aeef3b4f693e4c',
        'previous_history_file': 'archive/el-reno-2013-history-d8f16d55b9486b164efd.json',
        'previous_history_wire': '76d004265a94ce86d84b31c9da9a8af9337d01e9f9a5f73cd38e62cfc1004656',
        'history_file': 'archive/el-reno-2013-history-01c3558ce34b53eaa897.json',
        'history_wire': 'eec6e077f9412abecb9e6d0e22797c90224c4ee12fed241cd89953fc7e623156',
        'previous_index_sha256': '0bf995552cbcc5a465d693778404b6921b2e32668aba1f5b20e0171cb823cfb6',
        'current_index_sha256': '944d3e850f0f6799e48c9c51b36430c202b9bf714aeb39b71fea1d7a6acb43d5',
        'candidate_sha256': '967cab894585cd50815ff482d338bed97d31d8e18bbef5fee27c5f3f01a34fd0',
        'strings': 59,
        # The museum's own compounds the first three edges left. Its extra places are the reading
        # route labels, more locators and the review notes of observations and media.
        'prose_paths': (
            ('routes', '*', 'label'),
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'coverage'),
            ('media', '*', 'review', 'inspection'),
            ('media', '*', 'review', 'unreviewed'),
            ('media', '*', 'review', 'opening_motion_review'),
            ('media', '*', 'review', 'published_resource_provenance', 'scope'),
            ('media', '*', 'review', 'published_resource_provenance', 'time_conflict'),
        ),
        'recasts': (
            ('Read the moving-viewpoint example',
             'Read the example of a moving viewpoint', 1),
            ('Read the feature-tracking comparison',
             'Read the comparison based on feature tracking', 1),
            ('The inspected YouTube watch-page metadata identifies this channel as the uploader.',
             'The inspected metadata of the YouTube watch page identifies this channel as the uploader.', 1),
            ('This records the source-attributed copyright claimant, without independent ownership, '
             'camera-operation or reuse-permission verification.',
             'This records the copyright claimant the source names, without independent verification of '
             'ownership, of who operated the camera or of permission to reuse.', 1),
            ('The short-film Commons file description names Ray Bohac as author and links his creator publication '
             'C34EVyWRZbk.',
             'The Commons file description of the short film names Ray Bohac as author and links his creator '
             'publication C34EVyWRZbk.', 1),
            ('The short-film file history identifies Bidgee as the June 8, 2013 archive uploader and records a '
             'corrected MP4-to-OGV conversion.',
             'The file history of the short film identifies Bidgee as the June 8, 2013 archive uploader and '
             'records a corrected conversion from MP4 to OGV.', 1),
            ('Specific independent partial output compared at 320 and 1280; no camera originals or whole-paper '
             'audit.',
             'Specific independent partial output compared at 320 and 1280. No camera originals or audit of '
             'the whole paper.', 1),
            ('Original hosted-image identity is retained in each media transformation record.',
             'The identity of the original hosted image is retained in each media transformation record.', 1),
            ('Original government survey photograph under the NWS public-domain policy.',
             'Original government survey photograph under the NWS public domain policy.', 1),
            ('Watch-page metadata and three paused muted presentations inspected on October 11, 2026 UTC.',
             'Metadata of the watch page and three paused muted presentations inspected on October 11, 2026 '
             'UTC.', 1),
            ('Original camera-file identity and edit lineage are not established.',
             'The identity of the original camera file and the edit lineage are not established.', 1),
            ('Exact TornadoCentral upload EFwJAlg0qWc and ordinary YouTube embedded-player guidance.',
             'Exact TornadoCentral upload EFwJAlg0qWc and ordinary YouTube guidance for the embedded player.', 1),
            ('Ordinary unauthenticated watch-page metadata read October 12, 2026:',
             'Ordinary unauthenticated metadata of the watch page read October 12, 2026:', 1),
            ('Camera-original identity and complete edit lineage remain unestablished.',
             'The identity of the camera original and the complete edit lineage remain unestablished.', 1),
            ('all 20 six-frame ordered tiles and native first/last presentations.',
             'all 20 ordered tiles of six frames and native first/last presentations.', 1),
            ('This is not camera-original GoPro footage.',
             'This is not GoPro footage as it left the camera.', 1),
            ('Credit Ray Bohac, link the source and license, and identify extracted-frame or format changes without '
             'implying endorsement.',
             'Credit Ray Bohac, link the source and license, and identify extracted frames or changes of '
             'format without implying endorsement.', 1),
            ('Camera-original identity and full edit lineage remain unestablished.',
             'The identity of the camera original and the full edit lineage remain unestablished.', 1),
            ('Ordinary original-source watch link and attributed annotation only.',
             'Ordinary watch link to the original source and attributed annotation only.', 1),
            ('This is a published archive edition, not camera-original bytes.',
             'This is a published archive edition, not the bytes of the camera original.', 1),
            ('Complete nine-page text layer and full selected page images 3, 6, 7 and 8 inspected October 18, 2026 '
             'UTC.',
             'Complete text layer of all nine pages and full selected page images 3, 6, 7 and 8 inspected '
             'October 18, 2026 UTC.', 1),
            ('Hosted in the 2015 OU REU final-paper collection, not asserted here to be peer reviewed.',
             'Hosted in the 2015 OU REU collection of final papers, not asserted here to be peer reviewed.', 1),
            ('Selected-page coverage, not full-paper review.',
             'Coverage of selected pages, not a review of the full paper.', 1),
            ('Source-reported methods and limits only.',
             'Only the methods and limits the source reports.', 1),
            ('Section 3c, printed page 1756 (PDF page 8), field-passage paragraph; Figure 7, printed page 1757 (PDF '
             'page 9); Figure 2, printed page 1752 (PDF page 4), relative locator.',
             'Section 3c, printed page 1756 (PDF page 8), the paragraph on the passage through the field. '
             'Figure 7, printed page 1757 (PDF page 9). Figure 2, printed page 1752 (PDF page 4), relative '
             'locator.', 1),
            ('They compare the interpreted center with a RaXPol rotational-couplet position at 23:12:08 UTC.',
             'They compare the interpreted center with the position of a RaXPol rotational couplet at 23:12:08 '
             'UTC.', 1),
            ('Original-linked attributed analysis only; no human review, camera-original inspection, historical '
             'damage generation or temporal/spatial registration.',
             'Only attributed analysis linked to the original. No human review, inspection of the camera '
             'original, historical damage generation or temporal/spatial registration.', 1),
            ('The opening does not identify I-40 or Manning Street, establish the reported direction, locate the '
             'camera, or supply an event-clock alignment.',
             'The opening does not identify I-40 or Manning Street, establish the reported direction, locate '
             'the camera, or supply an alignment with the event clock.', 1),
            ('The description’s raw-video wording does not verify original-camera lineage or continuous edit '
             'identity.',
             'The description’s wording about raw video does not verify a lineage from the original camera or '
             'continuous edit identity.', 1),
            ('No audio, later-film, coordinate or historical registration acceptance.',
             'No acceptance of audio, of the later film, of coordinates or of historical registration.', 1),
            ('They compare the movement with a near-contemporaneous spatially filtered dual-Doppler field, '
             'including roughly 20 m/s tornado-relative radial inflow near the feature.',
             'They compare the movement with a spatially filtered dual-Doppler field from nearly the same '
             'time, including roughly 20 m/s tornado-relative radial inflow near the feature.', 1),
            ('Particle-following assumption, photo-plane geometry and spatial filtering matter.',
             'The assumption that particles follow the flow, the geometry of the photo plane and spatial '
             'filtering matter.', 1),
            ('No raw video/calibration package acquired; the source-specific photo plane and 238 degree azimuth are '
             'not assigned to Nolte.',
             'No raw video/calibration package acquired. The photo plane and 238 degree azimuth specific to '
             'the source are not assigned to Nolte.', 1),
            ('Figure 6(a), printed page 1756 / PDF page 8; Section 2 and Figure 1 for source-reported site 1 '
             'context.',
             'Figure 6(a), printed page 1756 / PDF page 8. Section 2 and Figure 1 for the context of site 1 as '
             'the source reports it.', 1),
            ('Its image-right transition narrows locally against paler dust or haze.',
             'Its transition on the right of the image narrows locally against paler dust or haze.', 1),
            ('Only an independently authored coarse partial interpretation is admitted at the reported whole-second '
             'label.',
             'Only an independently authored coarse partial interpretation is admitted at the reported label '
             'in whole seconds.', 1),
            ('Opposite outline, upper connection, lowest termination, physical dimensions, camera calibration and '
             'inter-source clock accuracy remain unknown.',
             'Opposite outline, upper connection, lowest termination, physical dimensions, camera calibration '
             'and the relative accuracy of the clocks of different sources remain unknown.', 1),
            ('Their 23:13:30 UTC high-current network case was not video confirmed.',
             'Their 23:13:30 UTC network case with high current was not video confirmed.', 1),
            ('Attributed 2015 REU final-paper results, not an independent Atlas match.',
             'Attributed results of a 2015 REU final paper, not an independent Atlas match.', 1),
            ('The radar background has the separate minute-only label 2315 UTC.',
             'The radar background has the separate label 2315 UTC, which gives no seconds.', 1),
            ('The flash label has whole-second precision, not established clock accuracy.',
             'The flash label has a precision of whole seconds, not established clock accuracy.', 1),
            ('Radar seconds and a numerical flash-radar time difference are unknown.',
             'Radar seconds and a numerical time difference between flash and radar are unknown.', 1),
            ('Figure 7 cross-section planes pass through the median location of plotted OKLMA sources, not a camera '
             'or exact ground-strike point.',
             'The planes of the Figure 7 cross sections pass through the median location of plotted OKLMA '
             'sources, not a camera or the exact point where the flash struck the ground.', 1),
            ('No human review, camera-clock verification or spatial registration is claimed.',
             'No human review, verification of the camera clock or spatial registration is claimed.', 1),
            ('The published upload provides another published-source route into the event, alongside the '
             'photographs and radar accounts.',
             'The published upload provides another route into the event through a published source, alongside '
             'the photographs and radar accounts.', 1),
            ('No exact match to a published photograph, capture-time correction, numerical camera pose, visible '
             'width or continuous appearance interval is established.',
             'No exact match to a published photograph, correction of the capture time, numerical camera pose, '
             'visible width or continuous appearance interval is established.', 1),
            ('Copyright and camera-original lineage remain independently unresolved.',
             'Copyright and the lineage of the camera original remain independently unresolved.', 1),
            ('Settled presented-frame observations were checked while paused and muted.',
             'Observations of settled presented frames were checked while paused and muted.', 1),
            ('Later sampled views include vehicle occlusion and low-contrast wet-window scenery.',
             'Later sampled views include vehicle occlusion and scenery of low contrast through a wet window.', 1),
            ('The source camera-model and vehicle wording do not recover a camera calibration.',
             'The source wording on the camera model and the vehicle does not recover a camera calibration.', 1),
            ('Audio, complete passage, source-camera files, edit continuity and historical registration.',
             'Audio, complete passage, files from the source camera, edit continuity and historical '
             'registration.', 1),
            ('Previous four-frame sparse inspection and uninspected remainder/audio remain distinct.',
             'The previous sparse inspection of four frames and the uninspected remainder/audio remain '
             'distinct.', 1),
            ('The complete decoded opening-frame PNG from the exact archived OGV,',
             'The complete decoded PNG of the opening frame from the exact archived OGV,', 1),
            ('This selected decoded frame does not establish a source-original camera timestamp, complete funnel '
             'boundary or damaging-wind extent.',
             'This selected decoded frame does not establish an original camera timestamp from the source, a '
             'complete funnel boundary or the extent of damaging wind.', 1),
            ('Camera-original pixels and metadata, continuous motion, metric geometry and absolute capture time.',
             'Pixels and metadata of the camera original, continuous motion, metric geometry and absolute '
             'capture time.', 1),
            ('Retained presentation includes player controls, not camera-original frame bytes.',
             'Retained presentation includes player controls, not the frame bytes of the camera original.', 1),
            ('No confidently traceable complete tornado-body outline or individually separable sub-vortex boundary '
             'was established in these six samples.',
             'No confidently traceable complete outline of the tornado body or individually separable '
             'subvortex boundary was established in these six samples.', 1),
            ('The source title’s multiple-funnels wording is reported, not a claim that the inspected samples '
             'resolve those boundaries.',
             'The source title’s wording about multiple funnels is reported, not a claim that the inspected '
             'samples resolve those boundaries.', 1),
            ('No complete-film, audio or continuous-motion inspection.',
             'No inspection of the complete film, the audio or continuous motion.', 1),
            ('Historical UTC, camera position, viewing direction, lens calibration, physical width and '
             'damaging-wind boundary remain unregistered.',
             'Historical UTC, camera position, viewing direction, lens calibration, physical width and the '
             'boundary of damaging wind remain unregistered.', 1),
            ('One retained original-player view near 20 seconds was compared qualitatively, without asserting '
             'exact-frame equivalence.',
             'One retained view in the original player near 20 seconds was compared qualitatively, without '
             'asserting that it shows exactly the same frame.', 1),
            ('Complete visual passage, audio, unsampled exposures, exact correspondence between edits, '
             'camera-original data and historical registration.',
             'Complete visual passage, audio, unsampled exposures, exact correspondence between edits, data of '
             'the camera original and historical registration.', 1),
            ('The offset-bearing IPTC field differs in clock basis from the visible 23:10Z overlay and existing '
             'reported photo label.',
             'The IPTC field that carries an offset differs in clock basis from the visible 23:10Z overlay and '
             'existing reported photo label.', 1),
            ('Curated public file-tag observations only.',
             'Only curated public observations of file tags.', 1),
            ('This is a source-relative documentary example of viewpoint and obstruction.',
             'This is a documentary example of viewpoint and obstruction, relative to its source.', 1),
            ('No UTC, metric geometry, full-funnel boundary, calibrated registration or continuous historical '
             'interval.',
             'No UTC, metric geometry, boundary of the full funnel, calibrated registration or continuous '
             'historical interval.', 1),
            ('Only this derivative of the licensed extended Commons edition, CC BY 3.0, original-upload license '
             'review June 12, 2013; attribution and changes retained.',
             'Only this derivative of the licensed extended Commons edition, CC BY 3.0, June 12, 2013 license '
             'review of the original upload. Attribution and changes retained.', 1),
            ('Both encoded streams decode 120 full-frame presentations.',
             'Both encoded streams decode 120 presentations of full frames.', 1),
            ('Normal-speed browser playback is a separate release control.',
             'Browser playback at normal speed is a separate release control.', 1),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-a8e2df981019736a0142.json',
        'previous_wire': 'ebeb1c453e3701459aad5f63468707b004d34f094fa542bc5c11f5b2116c47b8',
        'previous': 'a8e2df981019736a0142865325d1b3e11af30549f79ee26cf9aeef3b4f693e4c',
        'current_file': 'archive/el-reno-2013-8bdcf08071e5956acdb9.json',
        'current_wire': '5cb35c2d1f1284144e76c9af8e20c9abf4a7c5f16a3a5b486d5cbd88de9ff1b2',
        'current': '8bdcf08071e5956acdb9bbbfde2abf9794406f391bede7bdce386d87290d48a4',
        'previous_history_file': 'archive/el-reno-2013-history-01c3558ce34b53eaa897.json',
        'previous_history_wire': 'eec6e077f9412abecb9e6d0e22797c90224c4ee12fed241cd89953fc7e623156',
        'history_file': 'archive/el-reno-2013-history-8f547b6ea8bddb1fe07d.json',
        'history_wire': 'ff0972e158d63d2b8205601dc0913dc8330082abaa902a0e84dd78b2b11c9052',
        'previous_index_sha256': '944d3e850f0f6799e48c9c51b36430c202b9bf714aeb39b71fea1d7a6acb43d5',
        'current_index_sha256': '7f091daf1d36020d09a589fd389570a6598ff8b518b702fc3fc87f40bf068911',
        'candidate_sha256': 'f817e93b950e3af16d8ef2e7592285eb7326bb597a838daeebdd5f7d2de68dd3',
        'strings': 95,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'El Reno', 'Atlas', 'NWS', 'NOAA', 'EF3', 'EF5', 'UTC', 'PDF', 'OGV', 'MP4', 'GIF', 'IPTC', 'EXIF',
            'OU REU', 'Figure', 'PTS', 'CDT', 'PM',
        ),
        # The semicolons, dashes and compounds the fourth edge left in the museum's own words.
        # Its extra places are locators, source revisions and more review notes.
        'prose_paths': (
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'coverage'),
            ('media', '*', 'review', 'metadata_limits'),
            ('media', '*', 'review', 'opening_motion_review'),
            ('media', '*', 'review', 'published_resource_provenance', 'scope'),
            ('media', '*', 'review', 'source_comparison', 'inspection_basis'),
            ('media', '*', 'review', 'source_comparison', 'limits', '*'),
            ('media', '*', 'review', 'source_comparison', 'visibility_limits'),
            ('media', '*', 'review', 'source_warning'),
            ('media', '*', 'review', 'unreviewed'),
        ),
        # The first edge to name notes under a held key: place bases, time bases, one publication
        # note, the transformation notes of three linked films and one alt text.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('observations', '*', 'time', 'capture', 'basis'),
            ('observations', '*', 'time', 'event', 'basis'),
            ('observations', '*', 'time', 'publication'),
            ('media', '*', 'place', 'basis'),
            ('media', '*', 'place', 'reported', 'basis'),
            ('media', '*', 'time', 'alignment', 'basis'),
            ('media', '*', 'transformation'),
            ('media', '*', 'transformation', 'alt'),
        ),
        # Nine of the phrases also stand in these exhibit seed files, which changed with the dossier.
        # Each row gives the file, its digest before and its digest after.
        'seed_files': (
            ('exhibits/el-reno-2013/appearance-timeline.json',
             'db5c6470395b9e757298e7903d00a84f0a559efbc4276f72d5b56d93735266d7',
             '5d8d7bbbd4be6f3ca16799a0229bb67c4dfef60cc2e8ebd906ab36cbc930ad8a'),
            ('exhibits/el-reno-2013/observations.json',
             '121f2f5a2c6f410f8ccdefb5418d3e8a6feede5089066ae367150b5ce98ef3d8',
             '9a412737ec9aedc6073346aaedb700cb0e6984c931359a786d3f95fb8e6adfc8'),
            ('exhibits/el-reno-2013/timeline-media.json',
             '75668f0895fe2f7118c8787806751a67da1632da98e98e78f0ac45040fe392c5',
             '621a5ff5b3e9ecc92be532f03f7a89bff24dcc0474f75f16986a2ddfa61293f5'),
        ),
        'recasts': (
            ('Section 2, printed pages 2658 to 2659; Figure 4 panels a to c, page 2664; Figure 9 panels a to c, '
             'page 2672; Figure 11 panels a to c, page 2677.',
             'Section 2, printed pages 2658 to 2659. Figure 4 panels a to c, page 2664. Figure 9 panels a to '
             'c, page 2672. Figure 11 panels a to c, page 2677.', 1),
            ('NWS public-domain information policy, unless otherwise marked',
             'NWS public domain information policy, unless otherwise marked', 1),
            ('original PDF byte identity verified; this is an attributed scientific method example',
             'original PDF byte identity verified. This is an attributed scientific method example', 1),
            ('exact retained PDF rehashed; complete Figure 6 page',
             'exact retained PDF rehashed. Complete Figure 6 page', 1),
            ('Damage Photos, photograph 4; collection explicitly credited to NWS/NOAA survey personnel.',
             'Damage Photos, photograph 4. The collection is explicitly credited to NWS/NOAA survey personnel.', 1),
            ('retain their original separate review scope; no new footage sampling is claimed.',
             'retain their original separate review scope. No new footage sampling is claimed.', 1),
            ('thumbnails are hosted; embeddability does not grant republication rights.',
             'thumbnails are hosted. Embeddability does not grant republication rights.', 1),
            ('Both shipping encodes decoded fully; endpoints visually inspected.',
             'Both shipping encodes decoded fully. Endpoints visually inspected.', 1),
            ('The historical source title uses EF5; the final official El Reno damage rating is EF3.',
             'The historical source title uses EF5. The final official El Reno damage rating is EF3.', 1),
            ('A requested 120-second sample did not settle',
             'A requested sample at 120 seconds did not settle', 1),
            ('The requested 120-second sample did not settle.',
             'The requested sample at 120 seconds did not settle.', 1),
            ('Requested 120-second presentation did not settle.',
             'Requested presentation at 120 seconds did not settle.', 1),
            ('The file history describes an MP4-to-OGV conversion with a quality correction.',
             'The file history describes a conversion from MP4 to OGV with a quality correction.', 1),
            ('retains an early EF-5 label; the final official damage rating is EF3.',
             'retains an early EF-5 label. The final official damage rating is EF3.', 2),
            ('Figure 7 and caption, PDF page 11; measurement methods, pages 2 and 3.',
             'Figure 7 and caption, PDF page 11. Measurement methods, pages 2 and 3.', 1),
            ('Exact retained 11-page original PDF,',
             'Exact retained original PDF of 11 pages,', 1),
            ('Publication year 2014; retained original and selected inspection reviewed October 18, 2026.',
             'Publication year 2014. Retained original and selected inspection reviewed October 18, 2026.', 1),
            ('Attributed source text only; no registered point.',
             'Attributed source text only, with no registered point.', 15),
            ('Retained exhibit review; adapted without expanding inspection coverage.',
             'Retained exhibit review, adapted without expanding inspection coverage.', 2),
            ('does not replace the NWS 2.6-mile (about 4.2 km) maximum tornado width or final EF3 damage rating.',
             'does not replace the NWS maximum tornado width of 2.6 miles (about 4.2 km) or final EF3 damage '
             'rating.', 1),
            ('Source-reported survey dates in Section 2. No observation-level clock registration.',
             'Survey dates reported by the source in Section 2. No clock registration at the level of the '
             'observation.', 1),
            ('Original figure links only; no hosted or traced figure.',
             'Original figure links only, with no hosted or traced figure.', 1),
            ('Paper event identity; approximate passage and radar clock roles are attributed separately in the '
             'account.',
             'Paper event identity. Approximate passage and radar clock roles are attributed separately in the '
             'account.', 1),
            ('Section 2 collection-level survey date only.',
             'Section 2 survey date only, at the level of the collection.', 1),
            ('reported 23:24:52–23:24:55 UTC; radar comparison at 23:24:54.',
             'reported 23:24:52 to 23:24:55 UTC. Radar comparison at 23:24:54.', 1),
            ('Edge selection contributes reported 2–3 m/s velocity uncertainty.',
             'Edge selection contributes a reported velocity uncertainty of 2 to 3 m/s.', 1),
            ('Original paper and complete page 24 inspected; attributed paraphrase',
             'Original paper and complete page 24 inspected. Attributed paraphrase', 1),
            ('Figure 6 label; capture-clock and inter-source error unquantified.',
             'Figure 6 label. Capture clock error and error between sources unquantified.', 1),
            ('or tornado-position coordinate.',
             'or coordinate of the tornado position.', 1),
            ('Attributed publication facts and independent schematic only; no calibrated historical geometry or '
             'continuous registration.',
             'Attributed publication facts and independent schematic only, with no calibrated historical '
             'geometry or continuous registration.', 1),
            ('identified as Figure 10 in Section 4.3a on page 7; Figure 11 on page 7; methods page 3 and discussion '
             'page 8.',
             'identified as Figure 10 in Section 4.3a on page 7. Figure 11 on page 7. Methods page 3 and '
             'discussion page 8.', 1),
            ('2015 OU REU final-paper collection; exact publication day unestablished.',
             '2015 OU REU collection of final papers. Exact publication day unestablished.', 1),
            ('Published cross-section plane labels are not a camera, tornado or exact ground-strike position.',
             'Published cross section plane labels are not a camera, tornado or exact ground strike position.', 1),
            ("photograph in the account's image sequence; filename 053113time604tornado1.jpg.",
             "photograph in the account's image sequence. Filename 053113time604tornado1.jpg.", 1),
            ("The route map's top-left portion, including the labeled observation stops, was visually checked.",
             "The route map's top left portion, including the labeled observation stops, was visually checked.", 2),
            ('after the 6:05 PM sequence; filename 053113tornado609IMG2575highlyprocessed.jpg.',
             'after the 6:05 PM sequence. Filename 053113tornado609IMG2575highlyprocessed.jpg.', 1),
            ('beneath a low-contrast dark cloud boundary.',
             'beneath a dark cloud boundary of low contrast.', 1),
            (' seconds; paused sample, not an interval.',
             ' seconds, a paused sample and not an interval.', 7),
            ('GIF frame 151; wseNWRT_Reflectivity_20130531-230137_00.51.png',
             'GIF frame 151, wseNWRT_Reflectivity_20130531-230137_00.51.png', 1),
            ('does not itself state a time zone; this clock interpretation is explicit, not an independent '
             'calibration.',
             'does not itself state a time zone. This clock interpretation is explicit, not an independent '
             'calibration.', 2),
            ('exposed timber and debris in front; sections of the exterior walls remain standing.',
             'exposed timber and debris in front. Sections of the exterior walls remain standing.', 1),
            ('looking southwest or west; that description is not a calibrated camera position.',
             'looking southwest or west. That description is not a calibrated camera position.', 1),
            ('Inspected upload description only; numerical pose is unverified.',
             'Inspected upload description only. Numerical pose is unverified.', 1),
            ('External published watch-page link only.',
             'External link only, to the published watch page.', 1),
            ('identified by source card; inspection scope is recorded separately.',
             'identified by source card. Inspection scope is recorded separately.', 1),
            ('Source event association only; camera and feature coordinates remain unregistered.',
             'Source event association only. Camera and feature coordinates remain unregistered.', 1),
            ('remains an external source; the separately identified opening derivative is hosted by Atlas.',
             'remains an external source. The separately identified opening derivative is hosted by Atlas.', 1),
            ('Source event association only; the camera and observed features have no assigned coordinates.',
             'Source event association only. The camera and observed features have no assigned coordinates.', 1),
            ('120 ordered consecutive presentations; separate licensed teaching derivative recorded.',
             '120 ordered consecutive presentations. Separate licensed teaching derivative recorded.', 1),
            ('Ordinary source-page watch link to the licensed full archived film.',
             'Ordinary source page watch link to the licensed full archived film.', 1),
            ('independent camera witnesses; their shot correspondence has not been mapped.',
             'independent camera witnesses. Their shot correspondence has not been mapped.', 1),
            ('No camera or visible-feature coordinates are inferred.',
             'No coordinates of the camera or of a visible feature are inferred.', 1),
            ('External source-page film link. No Atlas-hosted video, still, generated imagery or automatic '
             'third-party player request.',
             'External source page film link. No video, still or generated imagery hosted by Atlas, and no '
             "automatic request to a third party's player.", 1),
            ('The comparison supplies original external links; private inspection screenshots and movie frames are '
             'not hosted.',
             'The comparison supplies original external links. Private inspection screenshots and movie frames '
             'are not hosted.', 4),
            ('The video decoded at 1920 by 1080; the saved presentation is',
             'The video decoded at 1920 by 1080. The saved presentation is', 2),
            ('External links only; no new hosting.',
             'External links only, with no new hosting.', 1),
            ('Only the readable whole second is retained; no fraction is inferred from playback metadata.',
             'Only the readable whole second is retained. No fraction is inferred from playback metadata.', 2),
            ('.jpg; complete published 1920 by 1080 JPEG,',
             '.jpg, the complete published 1920 by 1080 JPEG,', 3),
            ('Attributed recalled camera context only; no surveyed camera or tornado point.',
             'Attributed recalled camera context only, with no surveyed camera or tornado point.', 3),
            ('EXIF times have no authenticated UTC offset; the first retains raw IPTC',
             'EXIF times have no authenticated UTC offset, and the first retains raw IPTC', 3),
            ('Extended Commons edition; source PTS [0,4), stream 0:v:0; first 120 consecutive presentations.',
             'Extended Commons edition. Source PTS [0,4), stream 0:v:0. First 120 consecutive presentations.', 1),
            ('Original archive title retains early EF5; final official damage rating is EF3.',
             'Original archive title retains early EF5. Final official damage rating is EF3.', 1),
            ('Nonfatal source demux warning preserved; decoder and encoder returned successfully.',
             'Nonfatal source demux warning preserved. Decoder and encoder returned successfully.', 1),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-8bdcf08071e5956acdb9.json',
        'previous_wire': '5cb35c2d1f1284144e76c9af8e20c9abf4a7c5f16a3a5b486d5cbd88de9ff1b2',
        'previous': '8bdcf08071e5956acdb9bbbfde2abf9794406f391bede7bdce386d87290d48a4',
        'current_file': 'archive/el-reno-2013-66eb662b280018119c29.json',
        'current_wire': '118f7cb30003766bd83397fe7268ba67a10bf29fb4f0bcadcdfe55d86bd02767',
        'current': '66eb662b280018119c2999790fc750e4975272b1a1e34df119b45479dc2373b2',
        'previous_history_file': 'archive/el-reno-2013-history-8f547b6ea8bddb1fe07d.json',
        'previous_history_wire': 'ff0972e158d63d2b8205601dc0913dc8330082abaa902a0e84dd78b2b11c9052',
        'history_file': 'archive/el-reno-2013-history-30990d28db42484c1c8f.json',
        'history_wire': 'c7ac90c17f7361a1ca2f784c592fe0bb1f218d64801e08abb04463732cebba3a',
        'previous_index_sha256': '7f091daf1d36020d09a589fd389570a6598ff8b518b702fc3fc87f40bf068911',
        'current_index_sha256': '88881d2bcc4bd800c15c9b856f653bce22544469793140993bff6c2d79950430',
        'candidate_sha256': 'cb9dd7ad59271dd058a98c6399a9607e526d3b62c765442a59ffa7140d0dd84e',
        'strings': 14,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'El Reno', 'Atlas', 'NWS', 'NOAA', 'EF3', 'EF5', 'UTC', 'PDF', 'OGV', 'MP4', 'GIF', 'IPTC', 'EXIF',
            'OU REU', 'Figure', 'PTS', 'CDT', 'PM',
        ),
        # Three sentences the El Reno page shows used the word registered for placing a view in time or
        # space, or for recording how a video was cut. Their extra places are the review notes of the
        # media rows and the limits of a source comparison.
        'prose_paths': (
            ('media', '*', 'review'),
            ('media', '*', 'review', 'source_comparison', 'limits', '*'),
        ),
        # The three sentences stand in these exhibit seed files, which changed with the dossier. Seven
        # more sentences with the word stand in the seed files alone, so each has a count of 0 below.
        # Each row gives the file, its digest before and its digest after.
        'seed_files': (
            ('exhibits/el-reno-2013/appearance-timeline.json',
             '5d8d7bbbd4be6f3ca16799a0229bb67c4dfef60cc2e8ebd906ab36cbc930ad8a',
             'f99f2c93443666905f15ee70687a9ee981a0221d40b9f2e8efb5013e5fd2cd95'),
            ('exhibits/el-reno-2013/footage.json',
             'a4ce45f396de55b4ae8ea8fad8cb5ca2ef8a942da980d0aef53e043492ec49fa',
             'b342d28a86e1cb5bd7385877c5b3e668cb1944c4a56562d029db1937e8e6fd02'),
            ('exhibits/el-reno-2013/observations.json',
             '9a412737ec9aedc6073346aaedb700cb0e6984c931359a786d3f95fb8e6adfc8',
             'f8b94f6b53e678d71331712f4b1bbf143bd5fe09d713ee4765f575ded588a118'),
        ),
        'recasts': (
            ("The passages register the upload's edit and its caption clock.",
             "The passages record the upload's edit and its caption clock.", 8),
            ('This sample is registered independently of earlier views.',
             'This sample is placed in time independently of earlier views.', 2),
            ('Camera pose, lens, physical width, depth and complete tornado boundary are unregistered.',
             'Camera pose, lens, physical width, depth and the complete tornado boundary have not been '
             'established.', 4),
            ('El Reno Survey Project: time and location registration',
             'El Reno Survey Project: locating and synchronizing storm imagery', 0),
            ('That is the methodological precedent for the next registration stage.',
             "That method is the precedent for this exhibit's next stage, placing views in time and space.", 0),
            ('Compare registered viewpoints with the documented circulation.',
             'Compare views of known time and camera position with the documented circulation.', 0),
            ('Review the surrounding shots continuously and register any edits.',
             'Review the surrounding shots continuously and record any edits.', 0),
            ('The survey project preserves a timing registration, but this hosted player reports that its video is '
             'unavailable.',
             'The survey project preserves a timing record for this video, but this hosted player reports that '
             'the video is unavailable.', 0),
            ('because all three help register a view.',
             'because all three help place a view in time and space.', 0),
            ('Figure 13(a) is context rather than an additional registered exposure or independently established '
             'correspondence with the camera original.',
             'Figure 13(a) is context. It is not an additional admitted exposure, and it is not an '
             'independently established correspondence with the camera original.', 0),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-66eb662b280018119c29.json',
        'previous_wire': '118f7cb30003766bd83397fe7268ba67a10bf29fb4f0bcadcdfe55d86bd02767',
        'previous': '66eb662b280018119c2999790fc750e4975272b1a1e34df119b45479dc2373b2',
        'current_file': 'archive/el-reno-2013-2364ebd07646b58ec0c6.json',
        'current_wire': 'cc726406efc5d9bbbd85d0501eea7d6868b2e9341879c0ea2963637b1fca1bbd',
        'current': '2364ebd07646b58ec0c6175944da1a60cbebb6ba1e96563c6c8858e3b7a4b46d',
        'previous_history_file': 'archive/el-reno-2013-history-30990d28db42484c1c8f.json',
        'previous_history_wire': 'c7ac90c17f7361a1ca2f784c592fe0bb1f218d64801e08abb04463732cebba3a',
        'history_file': 'archive/el-reno-2013-history-fd9fa107216485d051b7.json',
        'history_wire': '4e70ce10cc501604e276b518e04bd26f1d7e6e633bc2d65293ef9fc859e74c92',
        'previous_index_sha256': '88881d2bcc4bd800c15c9b856f653bce22544469793140993bff6c2d79950430',
        'current_index_sha256': '036c5814c0f1eb10271e6829a31a29ef381d89d62e8e6a4b1c753b087988e022',
        'candidate_sha256': 'c9756a1401beb933cd89caa83183b95d8e6535246bc35fbbe20f2d3b03732d8d',
        # No sentence of the dossier changes. Apart from the publication review, the one leaf that
        # moves is the digest of an input.
        'strings': 0,
        # The archive builds its own view of the event from this configuration file. The file held
        # three sentences in the words the fifth edge replaced in the dossier, and it now holds them
        # in the words of that edge. The dossier lists the file as an input and names the new digest.
        # The row gives the file, its digest before and its digest after.
        'seed_files': (
            ('research/archive-dossiers.json',
             'fd176be458b5f7663cd11e20532b36bcc0cfc459ed46e94de15a20bf864512b4',
             '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0'),
        ),
        # The three sentences, as the fifth edge names them. The dossier held none of the old ones
        # any more, so each has a count of 0.
        'recasts': (
            ('Section 2, printed pages 2658 to 2659; Figure 4 panels a to c, page 2664; Figure 9 panels a to c, '
             'page 2672; Figure 11 panels a to c, page 2677.',
             'Section 2, printed pages 2658 to 2659. Figure 4 panels a to c, page 2664. Figure 9 panels a to '
             'c, page 2672. Figure 11 panels a to c, page 2677.', 0),
            ('Attributed source text only; no registered point.',
             'Attributed source text only, with no registered point.', 0),
            ('Retained exhibit review; adapted without expanding inspection coverage.',
             'Retained exhibit review, adapted without expanding inspection coverage.', 0),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-2364ebd07646b58ec0c6.json',
        'previous_wire': 'cc726406efc5d9bbbd85d0501eea7d6868b2e9341879c0ea2963637b1fca1bbd',
        'previous': '2364ebd07646b58ec0c6175944da1a60cbebb6ba1e96563c6c8858e3b7a4b46d',
        'current_file': 'archive/el-reno-2013-d038ea5d8b351e91eabd.json',
        'current_wire': 'f3cb20199206ae3cded469becfe84bd361b3d725f9c4bcb07664ae93a8e4a5c9',
        'current': 'd038ea5d8b351e91eabdf2448ae9c5eef4215d2e84ce43e5ccfdd0de337961bc',
        'previous_history_file': 'archive/el-reno-2013-history-fd9fa107216485d051b7.json',
        'previous_history_wire': '4e70ce10cc501604e276b518e04bd26f1d7e6e633bc2d65293ef9fc859e74c92',
        'history_file': 'archive/el-reno-2013-history-733440e3a2adf8fb5896.json',
        'history_wire': '630c8da73224bde7c2f353db9487a9fc167292c0b2e7e70cea67e8d8c59340d5',
        'previous_index_sha256': '036c5814c0f1eb10271e6829a31a29ef381d89d62e8e6a4b1c753b087988e022',
        'current_index_sha256': '6a5c36706d26f68a7ccd5a310ede6d0f51a4990de023d0ab57ec3e7c3b4459bb',
        'candidate_sha256': '57a0df517f06def94408c92722acd67110b70aa148cdba481b0ff041c7580c70',
        # No sentence of the dossier changes, and the edge names no phrase.
        'strings': 0,
        'recasts': (),
        # The dossier listed the whole configuration file and lists its own entry of it from here on.
        # The row gives the file, the digest the dossier listed, the entry and its digest.
        'input_parts': (
            ('research/archive-dossiers.json',
             '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0',
             'research/archive-dossiers.json#el-reno-2013',
             'df0a65da702610a77409f090320638b7de513f423351f2fe60361836d9e91863'),
        ),
    }, {
        'previous_file': 'archive/el-reno-2013-d038ea5d8b351e91eabd.json',
        'previous_wire': 'f3cb20199206ae3cded469becfe84bd361b3d725f9c4bcb07664ae93a8e4a5c9',
        'previous': 'd038ea5d8b351e91eabdf2448ae9c5eef4215d2e84ce43e5ccfdd0de337961bc',
        'current_file': 'archive/el-reno-2013-0f60011d17d7fcd41f88.json',
        'current_wire': '8d71cc0b5fa1a58de66b7bcc8b1a284e459d3d7e1275d836ca1f183473934339',
        'current': '0f60011d17d7fcd41f8875b6b7a00bc528460fb7a77beea42b26fffb82a8ca13',
        'previous_history_file': 'archive/el-reno-2013-history-733440e3a2adf8fb5896.json',
        'previous_history_wire': '630c8da73224bde7c2f353db9487a9fc167292c0b2e7e70cea67e8d8c59340d5',
        'history_file': 'archive/el-reno-2013-history-7eaa7cc39e740dea40d7.json',
        'history_wire': 'eeee431f59fb6c63e74df9da926ee197faa55267e188382b61bb55ca952d1ba0',
        'previous_index_sha256': '6a5c36706d26f68a7ccd5a310ede6d0f51a4990de023d0ab57ec3e7c3b4459bb',
        'current_index_sha256': 'd1ce5294f57827f2a0c1d35c694b08c48de95ed8d062e5e30c0697cc9759a411',
        'candidate_sha256': '0fe9dc6eef10aac22fa57458d7779f2598a4f559970fd1bad4bcd38d32df3910',
        'strings': 21,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'El Reno', 'Atlas', 'NWS', 'NOAA', 'EF3', 'EF5', 'UTC', 'PDF', 'Figure', 'Section', 'OKLMA', 'REU',
            'Nolte', 'GoPro', '23:15:19',
        ),
        # The reader notes that used the word registered, or a form of it. Their extra places are the
        # locator of one source and the review notes of observations and media.
        'prose_paths': (
            ('sources', '*', 'locator'),
            ('observations', '*', 'review'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'unreviewed'),
        ),
        # One of the notes also stands in the entry of this event in the configuration file.
        'seed_files': (
            ('research/archive-dossiers.json#el-reno-2013',
             'df0a65da702610a77409f090320638b7de513f423351f2fe60361836d9e91863',
             'ce760b8bd6f26a86c62e3d085db2e697864dbff2778befa260f44065d1455633'),
        ),
        'recasts': (
            ('A cut review of the whole upload registers four passages,',
             'A cut review of the whole upload records four passages,', 1),
            ('No human review or independent registration claimed.',
             'No human review or independently established time and camera position is claimed.', 1),
            ('synchronized footage or registered appearance.',
             'synchronized footage or view tied to a known time and camera position.', 1),
            ('historical damage generation or temporal/spatial registration.',
             'historical damage generation or view tied to a known time and camera position.', 1),
            ('of coordinates or of historical registration.',
             'of coordinates or of a historical time and camera position.', 1),
            ('with no calibrated historical geometry or continuous registration.',
             'with no calibrated historical geometry and no continuous view tied to a known time and camera '
             'position.', 1),
            ('and no clock correction or registered appearance interval.',
             'no clock correction, and no interval of appearance tied to a known time and camera position.', 1),
            ('No camera offset, alignment, geometry or registered appearance is supplied.',
             'No camera offset, alignment or geometry is supplied, and no appearance tied to a known time and '
             'camera position.', 1),
            ('Exact camera coordinates and capture time remain unregistered.',
             'Exact camera coordinates and capture time have not been established.', 1),
            ('No human review, verification of the camera clock or spatial registration is claimed.',
             'No human review, camera clock verification or spatial registration is claimed.', 1),
            ('No human visitor or historical registration acceptance.',
             'No acceptance by a human visitor, and no acceptance of a historical time and camera position.', 1),
            ('physical width and complete circulation are unregistered.',
             'physical width and complete circulation have not been established.', 2),
            ('edit continuity and historical registration.',
             'edit continuity and the historical time and camera position.', 1),
            ('the boundary of damaging wind remain unregistered.',
             'the boundary of damaging wind have not been established.', 1),
            ('data of the camera original and historical registration.',
             'data of the camera original and the historical time and camera position.', 1),
            ('No physical shape, width, lens or complete tornado boundary is registered.',
             'No physical shape, width, lens or complete tornado boundary has been established.', 3),
            ('calibrated registration or continuous historical interval.',
             'calibrated time and camera position or continuous historical interval.', 1),
            ('No interval of historically registered visual appearance is published.',
             'No interval of visual appearance tied to a known time and camera position is published.', 1),
        ),
    }),
    'greensburg-2007': ({
        'previous_file': 'archive/greensburg-2007-c4d47704a89025e2fc66.json',
        'previous_wire': '0a19be127840656c88eff706b967de04f896f998e159face887ec95a8f79be04',
        'previous': 'c4d47704a89025e2fc66e70ffe25eeaa30b9d77d863fc8abc55a6735f8bad937',
        'current_file': 'archive/greensburg-2007-357484bef07c3db692eb.json',
        'current_wire': 'a4b7fecef099b9adeea16f0ecd58a9efdfb9b9e516c834db06497d503c28f1a5',
        'current': '357484bef07c3db692eb03e569fb2b36bcd49f6ad1ab3c45948d9e5ba20fba12',
        'previous_history_file': 'archive/greensburg-2007-history-2cd4dc6a87a80a89b99c.json',
        'previous_history_wire': 'a3373ad2ea7465a0f1463b229107b865e55238466d93cfe1f76211b1c871f164',
        'history_file': 'archive/greensburg-2007-history-ae28d53bfb24bc15d988.json',
        'history_wire': '0d32133df759a9cfdf85a00eced4053638c27e9a2ed86fa59ba366a5e9f1a778',
        'previous_index_sha256': 'dd52b7015974001713af2263507c928e58f3fa355d8c5a4f58b6cd029bfe927e',
        'current_index_sha256': '587d190bb3df757613f546eb96d00b3c27eb064dfdfd8bb4da29aea42be0346b',
        'candidate_sha256': 'b8ba56809c9d59c41262b34e6d97abc7147c6ddbb3064d0cc74aed0ff99a1d9f',
        'strings': 17,
        # The authored dossier was published without a review, so this edge is also its first one.
        'first_review': True,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': ('Greensburg', 'Kiowa', 'Comanche', 'Doppler', 'CSV', 'May'),
        # Its extra places are the locator and revision notes of the sources, which the article page
        # repeats, and the title and locator of an observation.
        'prose_paths': (
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('observations', '*', 'title'),
            ('observations', '*', 'locator'),
        ),
        'recasts': (
            ('Existing source-derived catalogue records were read; the original gzip was not reacquired.',
             'Existing catalogue records derived from the source were read. The original gzip was not '
             'reacquired.', 1),
            ('Publisher of the city retrospective and recovery-context statements. City-limit counts retain their '
             'own scope.',
             'Publisher of the city retrospective and of statements that give recovery context. Counts within '
             'city limits retain their own scope.', 1),
            ('logical CSV record 53100; event 35937, Kiowa County,',
             'logical CSV record 53100. Event 35937, Kiowa County,', 1),
            ('Current event-detail app returned no readable record text.',
             'The current app for event details returned no readable record text.', 1),
            ('Anniversary report from 2008; precise publication date not established.',
             'Anniversary report from 2008. Precise publication date not established.', 1),
            ('Event account concerns May 4, 2007; the population statement is explicitly dated 2016.',
             'Event account concerns May 4, 2007. The population statement is explicitly dated 2016.', 1),
            ('Maintained-page update date unknown.',
             'The update date of the maintained page is unknown.', 1),
            ('Photo-review article text/captions read; no actual pixel inspection.',
             'Photo review article text/captions read. No actual pixel inspection.', 1),
            ('Maintained-page date is unknown; the site profile is now marked inactive.',
             'The date of the maintained page is unknown. The site profile is now marked inactive.', 1),
            ('Publication and update dates are unknown; event and recovery quantities retain their individual '
             'scopes.',
             'Publication and update dates are unknown. Event and recovery quantities retain their individual '
             'scopes.', 1),
            ('Item-specific ownership remains unresolved for the linked gallery photographs.',
             'The ownership of each linked gallery photograph remains unresolved.', 1),
            ('35934 narrative and continuation fields;35937 opening narrative',
             '35934 narrative and continuation fields, and 35937 opening narrative', 1),
            ('The narrative does not establish an oil-release volume, camera location or surveyed route.',
             'The narrative does not establish a volume for the oil release, a camera location or a surveyed '
             'route.', 1),
            ('It attributes the looping interpretation to Doppler radar and ground-survey evidence.',
             'It attributes the looping interpretation to Doppler radar and ground survey evidence.', 1),
            ('Segment fields and a whole-event summary',
             'Segment fields and a summary for the whole event', 1),
            ('Hazardous-material response after the tornado',
             'Hazardous material response after the tornado', 1),
            ('These are agency-reported response and collection stages.',
             'These are response and collection stages reported by the agency.', 1),
        ),
    }, {
        'previous_file': 'archive/greensburg-2007-357484bef07c3db692eb.json',
        'previous_wire': 'a4b7fecef099b9adeea16f0ecd58a9efdfb9b9e516c834db06497d503c28f1a5',
        'previous': '357484bef07c3db692eb03e569fb2b36bcd49f6ad1ab3c45948d9e5ba20fba12',
        'current_file': 'archive/greensburg-2007-31ac6b0ea72a83c44669.json',
        'current_wire': '028fd9a4928f2a9a9b42b29cc14326faacf33955b8712f7ca8a5c5c6aede1051',
        'current': '31ac6b0ea72a83c44669a59b642d9e454a69f96c983d09a634f752b7412d0224',
        'previous_history_file': 'archive/greensburg-2007-history-ae28d53bfb24bc15d988.json',
        'previous_history_wire': '0d32133df759a9cfdf85a00eced4053638c27e9a2ed86fa59ba366a5e9f1a778',
        'history_file': 'archive/greensburg-2007-history-7931f826c8747a2cc662.json',
        'history_wire': '8321b9c366a9d2a0e672c17eb342a6e60771fe0c1bcdd5235edef466cc2d8adb',
        'previous_index_sha256': '587d190bb3df757613f546eb96d00b3c27eb064dfdfd8bb4da29aea42be0346b',
        'current_index_sha256': '686ed915d0d7ae7235279855376e733b001a4c5c0c987becb3df3a207ae9c635',
        'candidate_sha256': '236ba5ee3f49486b10d1d4678b08c1b7dfab82edf7dd53e727ebbc47ea2c10c5',
        'strings': 2,
        'names': ('Greensburg', 'Kiowa'),
        # The notes that say why a source record belongs to the event. The catalogue repeats them.
        'recasts': (
            ('Kiowa continuation fields; local rating retained.',
             'Kiowa continuation fields, with the local rating retained.', 1),
            ('support the association; no coordinate repair or event-field merge.',
             'support the association, with no coordinate repair and no merge of event fields.', 1),
        ),
    }, {
        'previous_file': 'archive/greensburg-2007-31ac6b0ea72a83c44669.json',
        'previous_wire': '028fd9a4928f2a9a9b42b29cc14326faacf33955b8712f7ca8a5c5c6aede1051',
        'previous': '31ac6b0ea72a83c44669a59b642d9e454a69f96c983d09a634f752b7412d0224',
        'current_file': 'archive/greensburg-2007-375b5ffa736ac44b3811.json',
        'current_wire': '24dbf17ea5e706e284939c6e9f88b09a46ac59305383cf41541e16bb7a53a3bd',
        'current': '375b5ffa736ac44b381177418a7c25a2cbfc9a4275df631f69ee5614ebfb0524',
        'previous_history_file': 'archive/greensburg-2007-history-7931f826c8747a2cc662.json',
        'previous_history_wire': '8321b9c366a9d2a0e672c17eb342a6e60771fe0c1bcdd5235edef466cc2d8adb',
        'history_file': 'archive/greensburg-2007-history-e1032de9df38c45d4355.json',
        'history_wire': '70e1fa813e4fe0122681f6960382798f36cd79ace09e8aa5a4b027c5bcde0133',
        'previous_index_sha256': '686ed915d0d7ae7235279855376e733b001a4c5c0c987becb3df3a207ae9c635',
        'current_index_sha256': '532b5803f006065ea6dc13bcdf2f3c2a8e09e681a75db4e1a6d3d835db772286',
        'candidate_sha256': 'c4cdc75c204fe0c31dc333a0fa0c3a24c0c897004204eba95add2bca88bab8a7',
        'strings': 2,
        'names': ('Comanche', 'Kiowa', 'Kansas'),
        # Each note stood after a reported value and now stands in the basis note beside it: the place or
        # clock, the value that stays, the note it loses, the basis note before, the sentence it gains
        # and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'place'),
             'Comanche and Kiowa Counties, Kansas',
             '; places retained as described by the source.',
             'Attributed source text and separate retained record endpoints. No new surveyed point, camera position '
             'or continuous track.',
             'Places are retained as described by the source.', 14),
        ),
        # One basis note under a place still held a semicolon.
        'held_notes': (('media', '*', 'place', 'basis'),),
        'recasts': (
            ('Caption wording only; no recovered camera location or bearing.',
             'Caption wording only, with no recovered camera location or bearing.', 2),
        ),
    }, {
        'previous_file': 'archive/greensburg-2007-375b5ffa736ac44b3811.json',
        'previous_wire': '24dbf17ea5e706e284939c6e9f88b09a46ac59305383cf41541e16bb7a53a3bd',
        'previous': '375b5ffa736ac44b381177418a7c25a2cbfc9a4275df631f69ee5614ebfb0524',
        'current_file': 'archive/greensburg-2007-c04e6b06b6d5ecd8a2ee.json',
        'current_wire': 'aefb85f200115652d664594f79fbb00f3a27bb31397a0a48567abaddbc640bef',
        'current': 'c04e6b06b6d5ecd8a2eedc193015afbba6b3cc20d391fc5ec2841fdbf86f402e',
        'previous_history_file': 'archive/greensburg-2007-history-e1032de9df38c45d4355.json',
        'previous_history_wire': '70e1fa813e4fe0122681f6960382798f36cd79ace09e8aa5a4b027c5bcde0133',
        'history_file': 'archive/greensburg-2007-history-881b1c4b5e2192b1c5c6.json',
        'history_wire': 'a03b1396b9da2e9408780b415432ee56a933795f3bcd612082aad2b3ce3b0abf',
        'previous_index_sha256': '532b5803f006065ea6dc13bcdf2f3c2a8e09e681a75db4e1a6d3d835db772286',
        'current_index_sha256': '9bb949f13bc3b1a3c7af5400b5e22517ce642ddab2d0feab3b69ef4e169dc4b2',
        'candidate_sha256': 'cee8a17e8c20f9d71d070f67fea2c6e4501690bfee868d84a8c89fe0729e326b',
        'strings': 17,
        'names': ('CSV',),
        # The review note of an observation and of a photograph.
        'prose_paths': (
            ('observations', '*', 'review'),
            ('media', '*', 'review'),
        ),
        # Five rows gave the two counties of the event as their reported place, where the source of the row names
        # one of them or neither: the row, the value before, the value now, the basis note before and what it gains.
        'corrected_places': tuple(('observations', row, 'Comanche and Kiowa Counties, Kansas', now,
                                   'Attributed source text and separate retained record endpoints. No new surveyed '
                                   'point, camera position or continuous track. Places are retained as described by '
                                   'the source.',
                                   SETTING + 'Comanche and Kiowa Counties, Kansas. ' + names) for row, now, names in (
            ('warning-sequence', 'Greensburg, Kan.',
             'The article names only Kiowa County.'),
            ('tornado-emergency-example', '5 miles south of Greensburg and central Kiowa County, KS',
             'The example names only Kiowa County.'),
            ('city-count-scope', 'Greensburg city limits, rural Pratt County and Stafford County',
             'The page names neither of those two counties.'),
            ('epa-response', 'Greensburg in Kiowa County, Kan.',
             'The profile names only Kiowa County.'),
            ('recovery-views', 'Main Street, Greensburg, Kansas',
             'The gallery names neither county.'),
        )),
        'recasts': (
            ('historical clock calibration or camera registration is claimed.',
             'historical clock calibration or recovered camera position or bearing is claimed.', 14),
            ('No common camera pose, before/after registration, recovery completeness',
             'No common camera pose, point by point match of the two views, recovery completeness', 1),
            ('hosting grant or calibrated registration.',
             'hosting grant or calibrated camera position or bearing.', 2),
        ),
    }),
    'udall-1955': ({
        'previous_file': 'archive/udall-1955-38073d38c17d165d603c.json',
        'previous_wire': 'f2f4f092e6317cae482906f03f3afbf9ae353df03dd3a0d08b0f9f1f25ccfd76',
        'previous': '38073d38c17d165d603c0d4522981f61ff42813ecbbae0fee43b4a84241331c1',
        'current_file': 'archive/udall-1955-0a9e6770c39b8597521b.json',
        'current_wire': '565c301037d468f25cb67a81d420955b2155b3db28638102b6c23ecc5e417276',
        'current': '0a9e6770c39b8597521b5d060d11a37c20357151be70bd473600419f4243ac31',
        'previous_history_file': 'archive/udall-1955-history-99b266abb180fa33d7ee.json',
        'previous_history_wire': '7ef6f0ff0b0a6a5058e59d9d1bba04e1c4a22eed974a17ca18931f418cb6d838',
        'history_file': 'archive/udall-1955-history-54cc2a7a50b7ff4c0629.json',
        'history_wire': 'f4d46a9af954e3c24b2fa108d660ea3a59b2b0fc2cf4e7796e818ded565e14c5',
        'previous_index_sha256': 'accc4f3fc8a469106b6d76c991e120357b6c2720139352583d3dc60e4aec4829',
        'current_index_sha256': '85c53320cfc487026efd705db3936c2392a4383d780be1f996f25211ea905630',
        'candidate_sha256': 'dd3f3b404068b19f70e3fd59c175c22d764f14f10abb7a854eb0630f8ffab588',
        'strings': 57,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'Udall', 'Blackwell', 'Kay', 'Sumner', 'Cowley', 'NWS', 'Norman', 'Wichita', 'Wheeler Martin', 'Valentine',
            'Methodist', 'Oklahoma', 'UTC', 'CSV', 'JPEG', 'SHA256', 'KANSAS', 'May', 'east.jpg', 'dead.jpg',
            'map.jpg', 'radar.jpg',
        ),
        # Its extra places are the summary, one rejected alternative of a record association, the title, locator
        # and revision of a source, and the title, locator and review note of an observation or a media item.
        'prose_paths': (
            ('summary',),
            ('records', '*', 'alternatives', '*'),
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('sources', '*', 'title'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('observations', '*', 'title'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'title'),
        ),
        'recasts': (
            ('A source-backed account of',
             'A sourced account of', 1),
            ('Rejected cross-event endpoint match to ncei:10096417,',
             'Rejected endpoint match across events to ncei:10096417,', 1),
            ('Source-record identity and documentary event association remain separate.',
             'Source record identity and documentary event association remain separate.', 1),
            ('Report introduction; UDALL, KANSAS section,',
             'Report introduction. UDALL, KANSAS section,', 1),
            ('Summary distinguishing the Blackwell and later Udall tornadoes; Oklahoma Tornado Table rows 9 and 10, '
             'including county progression, damage classification, whole-track dimensions and impact totals.',
             'Summary distinguishing the Blackwell and later Udall tornadoes. Oklahoma Tornado Table rows 9 '
             'and 10, including county progression, damage classification, dimensions for the whole track and '
             'impact totals.', 1),
            ('Agency hosting does not grant reuse of third-party photographs.',
             'Agency hosting does not grant reuse of photographs from third parties.', 1),
            ('five Udall-associated records and two separate Blackwell controls',
             'five records associated with Udall, and two separate Blackwell controls', 1),
            ('Udall-associated IDs 10096418, 10027629, 10027630, 10027631, 10027632; CSV logical records 146, 1365, '
             '1366, 1367, 1368. Separate Blackwell controls 10096417 and 10027628; CSV logical records 145 and '
             '1364.',
             'IDs associated with Udall: 10096418, 10027629, 10027630, 10027631, 10027632, with CSV logical '
             'records 146, 1365, 1366, 1367, 1368. Separate Blackwell controls 10096417 and 10027628, with CSV '
             'logical records 145 and 1364.', 1),
            ('Public source fields, attributed interpretation and original-source links.',
             'Public source fields, attributed interpretation and original source links.', 1),
            ('Original archive contents and report, regional forecast, map, radar and photograph-page routes.',
             'Original archive contents and the routes to the report, regional forecast, map and radar, and to '
             'the photograph pages.', 1),
            ('Index and linked source-page text inspected. No readable map or radar pixels/legend were established; '
             'refreshed radar access was unavailable.',
             'Index and the text of the linked source pages inspected. No readable map or radar pixels/legend '
             'were established. Refreshed radar access was unavailable.', 1),
            ('No archive-wide image clearance.',
             'No image clearance for the whole archive.', 1),
            ('Photograph-page captions and links, including the exact east.jpg cell',
             'Captions and links of the photograph page, including the exact east.jpg cell', 1),
            ('Other page-1 image pixels and all item-specific hosting rights remain unqualified.',
             'The other image pixels of page 1 and all hosting rights for each item remain unqualified.', 1),
            ('has its own byte identity and inspection record; other image objects were not acquired.',
             'has its own byte identity and inspection record. Other image objects were not acquired.', 1),
            ('Original-source links only. Government webpage hosting is not proof of federal photography or '
             'item-specific permission.',
             'Original source links only. Government webpage hosting is not proof of federal photography or of '
             'permission for a specific item.', 1),
            ('Complete NWS-served east.jpg, including its border and lower inscription. Photograph page 1 pairs '
             'this item with an eastward view from the top of the wrecked Valentine Station; the neighboring '
             'Methodist Church caption belongs to dead.jpg.',
             'Complete east.jpg as served by NWS, including its border and lower inscription. Photograph page '
             '1 pairs this item with an eastward view from the top of the wrecked Valentine Station. The '
             'neighboring Methodist Church caption belongs to dead.jpg.', 1),
            ('No camera-original file or other photograph was recovered.',
             'No original camera file or other photograph was recovered.', 1),
            ('NWS-served JPEG acquired October 21, 2026:',
             'JPEG served by NWS, acquired October 21, 2026:', 1),
            ('Original-source links and factual commentary only. Photographer and rights holder remain '
             'unidentified. The NWS general use policy distinguishes third-party imagery; archive custody does not '
             'establish federal authorship or item-specific hosting permission.',
             'Original source links and factual commentary only. Photographer and rights holder remain '
             'unidentified. The NWS general use policy distinguishes imagery that comes from third parties. '
             'Archive custody does not establish federal authorship or hosting permission for this item.', 1),
            ('Original photograph-page captions and links, including aid facilities and the water tower.',
             'Original captions and links of the photograph page, including aid facilities and the water '
             'tower.', 1),
            ('original photographer identities and item-specific reuse rights were not qualified.',
             'original photographer identities and reuse rights for each item were not qualified.', 1),
            ('Original-source links only. No third-party photograph is hosted or cleared by this page inspection.',
             'Original source links only. No photograph from a third party is hosted or cleared by this page '
             'inspection.', 1),
            ('A broad severe-weather forecast and its later caption',
             'A broad severe weather forecast and its later caption', 2),
            ('NWS Wichita archive, Second Warning Issued link; complete 608 by 436 pixel image including the '
             'typewritten forecast and later archive caption. Issue, valid-period and caption broadcast labels are '
             'kept distinct.',
             'NWS Wichita archive, Second Warning Issued link. Complete 608 by 436 pixel image including the '
             'typewritten forecast and later archive caption. Issue, valid period and caption broadcast labels '
             'are kept distinct.', 2),
            ('Original JPEG SHA256 8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5; 76308 bytes.',
             'Original JPEG SHA256 8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5, 76308 '
             'bytes.', 1),
            ('Reproduced under the NWS default public-domain use policy at',
             'Reproduced under the NWS default public domain use policy at', 1),
            ('identifies a separate third-party credit or contrary rights notice.',
             'identifies a separate credit to a third party or a contrary rights notice.', 1),
            ('This item-specific basis does not clear unrelated newspaper scans.',
             'This basis, specific to this item, does not clear unrelated newspaper scans.', 1),
            ('across a large city-defined region and requests immediate broadcast. Its heading has May 25 and an '
             'overtyped 4.36 PM issue label; the forecast period is 4.30 PM to 10 PM.',
             'across a large region defined by cities, and requests immediate broadcast. Its heading has May '
             '25 and an overtyped 4.36 PM issue label. The forecast period is 4.30 PM to 10 PM.', 1),
            ('The city-defined area is not converted into a polygon or explicit Blackwell warning.',
             'The area defined by cities is not converted into a polygon or explicit Blackwell warning.', 1),
            ('No human warning-receipt study, time calibration or spatial registration is claimed.',
             'No human study of warning receipt, no time calibration and no spatial registration is claimed.', 1),
            ('without a new survey, image-pixel inspection or measured local wind field.',
             'without a new survey, an inspection of image pixels or a measured local wind field.', 1),
            ('It does not bridge the exact retained Kay-Sumner endpoint discrepancy,',
             'It does not bridge the exact retained endpoint discrepancy between Kay and Sumner,', 1),
            ('Summary and Oklahoma Tornado Table row 10; retained records 10096418,',
             'Summary and Oklahoma Tornado Table row 10. Retained records 10096418,', 1),
            ('An unmatched Kay-Sumner coordinate boundary',
             'An unmatched coordinate boundary between Kay and Sumner', 1),
            ('10096418 spatial.end_point and 10027629 spatial.begin_point; both original retained '
             'longitude/latitude pairs.',
             '10096418 spatial.end_point and 10027629 spatial.begin_point, both original retained '
             'longitude/latitude pairs.', 1),
            ('All five candidate continuation fields and narratives are blank; later matching endpoints do not '
             'establish a surveyed moving track.',
             'All five candidate continuation fields and narratives are blank. Later matching endpoints do not '
             'establish a surveyed moving track.', 1),
            ('10096417 spatial.end_point; 10027628 and 10027629 spatial.begin_point; separate NWS Blackwell and '
             'Udall table rows.',
             '10096417 spatial.end_point. 10027628 and 10027629 spatial.begin_point. Separate NWS Blackwell '
             'and Udall table rows.', 1),
            ('and the start of Udall-associated 10027629.',
             'and the start of 10027629, which is associated with Udall.', 1),
            ('10096417 to 10027628 is the intended within-Blackwell comparison. The cross-event 10096417 to '
             '10027629 join is rejected. Neither Blackwell control is associated with Udall; coordinate equality '
             'alone cannot decide identity.',
             '10096417 to 10027628 is the intended comparison within Blackwell. The join from 10096417 to '
             '10027629 across events is rejected. Neither Blackwell control is associated with Udall. '
             'Coordinate equality alone cannot decide identity.', 1),
            ('Wheeler Martin passage; retained Cowley record 10027630 time, quality and provenance fields.',
             'Wheeler Martin passage. Retained Cowley record 10027630 time, quality and provenance fields.', 1),
            ('Catalogue UTC stays null with unresolved time-zone notes.',
             'Catalogue UTC stays null with unresolved time zone notes.', 1),
            ('Report introduction; NWS Norman Oklahoma Tornado Table row 10; direct-impact fields of the five '
             'retained Udall-associated records.',
             'Report introduction. NWS Norman Oklahoma Tornado Table row 10. Direct impact fields of the five '
             'retained records associated with Udall.', 1),
            ('A county field is not a new town-only count',
             'A county field is not a new count for the town alone', 1),
            ('10027631, 10027632; compare NWS Norman table row 10.',
             '10027631, 10027632. Compare NWS Norman table row 10.', 1),
            ('The other three rows report zero for both fields; the combined death count is 80.',
             'The other three rows report zero for both fields. The combined death count is 80.', 1),
            ('75 is the Cowley source-record allocation, not an independently established Udall town-only count. '
             'The whole-track total does not identify individual fatality places,',
             '75 is the allocation in the Cowley source record, not an independently established count for the '
             'town of Udall alone. The total for the whole track does not identify individual fatality places,', 1),
            ('on NWS Wichita photograph page 1; compared with the broad destruction account in the report Udall '
             'section.',
             'on NWS Wichita photograph page 1, compared with the broad destruction account in the report '
             'Udall section.', 1),
            ('Photographer and item-specific hosting rights remain unresolved; source links only.',
             'The photographer and the hosting rights for this item remain unresolved. Source links only.', 1),
            ('The maintained HTML report provides broad documentary context only; no exact building correspondence '
             'was established.',
             'The maintained HTML report provides broad documentary context only. No exact building '
             'correspondence was established.', 1),
            ('map.jpg and radar.jpg; exact east.jpg caption and separately inspected full JPEG.',
             'map.jpg and radar.jpg. Exact east.jpg caption and separately inspected full JPEG.', 1),
            ('has now been inspected and linked as eastward-aftermath-scene; the remaining photograph pages retain '
             'caption/link-only scope.',
             'has now been inspected and linked as eastward-aftermath-scene. The remaining photograph pages '
             'retain a scope of captions and links only.', 1),
            ('The east.jpg photograph has a recorded served-object identity but no recovered photographer, exact '
             'capture time, camera calibration or item-specific hosting basis.',
             'The east.jpg photograph has a recorded identity as a served object but no recovered '
             'photographer, exact capture time, camera calibration or hosting basis for this item.', 1),
            ('No historical appearance registration or surface-wind field is supplied.',
             'No historical appearance registration or surface wind field is supplied.', 1),
            ('UDALL, KANSAS: directional-damage paragraphs describing the municipal water tower,',
             'UDALL, KANSAS: paragraphs on directional damage describing the municipal water tower,', 1),
            ('The damaged block-distance transcription is omitted.',
             'The damaged transcription of a distance given in blocks is omitted.', 1),
            ('without a new survey, original-edition comparison or clock calibration.',
             'without a new survey, a comparison with the original edition or a clock calibration.', 1),
        ),
    }, {
        'previous_file': 'archive/udall-1955-0a9e6770c39b8597521b.json',
        'previous_wire': '565c301037d468f25cb67a81d420955b2155b3db28638102b6c23ecc5e417276',
        'previous': '0a9e6770c39b8597521b5d060d11a37c20357151be70bd473600419f4243ac31',
        'current_file': 'archive/udall-1955-3fb81acfc9200aa2fd9b.json',
        'current_wire': 'eb839ed5d50552d555e2e756fba1bce18521ea549fc8756df189a1d06e86d399',
        'current': '3fb81acfc9200aa2fd9b87a829c50c0b528d9a942955e8a2a3ca9ca0c035f203',
        'previous_history_file': 'archive/udall-1955-history-54cc2a7a50b7ff4c0629.json',
        'previous_history_wire': 'f4d46a9af954e3c24b2fa108d660ea3a59b2b0fc2cf4e7796e818ded565e14c5',
        'history_file': 'archive/udall-1955-history-a4f9c6d42b2cd669ca9f.json',
        'history_wire': '3cd1442ffca72ddd6e3d9b38d27c79fe2cbb8a443574e78ffb03645273538dce',
        'previous_index_sha256': '85c53320cfc487026efd705db3936c2392a4383d780be1f996f25211ea905630',
        'current_index_sha256': 'b730ea029988c905d3e0a3b2ad8090acf213d09bfe223f3bb9a114948f9e26e0',
        'candidate_sha256': '05bbb129e79d521981be30637a7ad542331b521731db9a85b82056d52626feab',
        'strings': 4,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'Udall', 'Blackwell', 'NWS', 'Atlas',
        ),
        # The four notes under a place or a transformation record that the first edge left: three
        # place bases and the alt text of the forecast document, which Blackwell holds word for word.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('media', '*', 'place', 'basis'),
            ('media', '*', 'transformation', 'alt'),
        ),
        'recasts': (
            ('Attributed document wording only; no registered location, warning polygon or camera point.',
             'Attributed document wording only, with no registered location, warning polygon or camera point.', 1),
            ('Typewritten severe-weather forecast with an overtyped issue time and immediate-broadcast request, '
             'above a later caption dated May 25, 1955.',
             'Typewritten severe weather forecast with an overtyped issue time and a request for immediate '
             'broadcast, above a later caption dated May 25, 1955.', 1),
            ('Source-reported qualitative viewpoint only.',
             'Qualitative viewpoint only, as reported by the source.', 1),
            ('Attributed source wording; no surveyed point or camera registration.',
             'Attributed source wording, with no surveyed point or camera registration.', 1),
        ),
    }, {
        'previous_file': 'archive/udall-1955-3fb81acfc9200aa2fd9b.json',
        'previous_wire': 'eb839ed5d50552d555e2e756fba1bce18521ea549fc8756df189a1d06e86d399',
        'previous': '3fb81acfc9200aa2fd9b87a829c50c0b528d9a942955e8a2a3ca9ca0c035f203',
        'current_file': 'archive/udall-1955-d489fead05c0abfebdac.json',
        'current_wire': '1dbae20f7efed470c170665817b862a8a0a9fd72606d8ebdc3039cce85106e58',
        'current': 'd489fead05c0abfebdac0dc5016241c29a4d0009cd3fc1a3bdd85da4e2fb9bcf',
        'previous_history_file': 'archive/udall-1955-history-a4f9c6d42b2cd669ca9f.json',
        'previous_history_wire': '3cd1442ffca72ddd6e3d9b38d27c79fe2cbb8a443574e78ffb03645273538dce',
        'history_file': 'archive/udall-1955-history-91356ef6c4d0c3037738.json',
        'history_wire': 'c7ceb98b63c2853a0c5852f1acc4a37ce363743cae196784b673d1e7d0717b73',
        'previous_index_sha256': 'b730ea029988c905d3e0a3b2ad8090acf213d09bfe223f3bb9a114948f9e26e0',
        'current_index_sha256': '0d7c50c850cd4e8fbed8c00f6f9f6e56eb54117000a908c9179f8a29b8e02cd0',
        'candidate_sha256': 'b5b4efc9ea148196734bad46d29172ad4c76a514f9f6bbef17d90723c3ac810c',
        'strings': 5,
        'names': ('Udall', 'Sumner', 'Cowley', 'Kay', 'NWS', 'UTC', 'ID'),
        # The notes that say why a source record belongs to the event. The catalogue repeats them.
        'recasts': (
            ('Each raw ID stays separate; no UTC, automatic join or surveyed track is inferred.',
             'Each raw ID stays separate, and no UTC, automatic join or surveyed track is inferred.', 5),
            ('does not match the next Sumner beginning [-97.25,37]; retain the discrepancy.',
             'does not match the next Sumner beginning [-97.25,37], and the discrepancy is retained.', 1),
            ('This is a county allocation, not a new town-only count.',
             'This is a county allocation, not a new count for the town alone.', 1),
            ('support consistency only; continuation and narrative fields are blank.',
             'support consistency only. Continuation and narrative fields are blank.', 1),
        ),
    }, {
        'previous_file': 'archive/udall-1955-d489fead05c0abfebdac.json',
        'previous_wire': '1dbae20f7efed470c170665817b862a8a0a9fd72606d8ebdc3039cce85106e58',
        'previous': 'd489fead05c0abfebdac0dc5016241c29a4d0009cd3fc1a3bdd85da4e2fb9bcf',
        'current_file': 'archive/udall-1955-a29df06f6815eb44950e.json',
        'current_wire': '74232d613ff8d50dde692adc26b25e5a8c3fb87890bce95eb7988682fe67e325',
        'current': 'a29df06f6815eb44950e44412dce21c263b9d4cb2603b46f64b2cbea4f9147c6',
        'previous_history_file': 'archive/udall-1955-history-91356ef6c4d0c3037738.json',
        'previous_history_wire': 'c7ceb98b63c2853a0c5852f1acc4a37ce363743cae196784b673d1e7d0717b73',
        'history_file': 'archive/udall-1955-history-48554931b838348a6c6f.json',
        'history_wire': '6e99276d849d3543caf00201963ac9803e0484969116afd20c691dd59c44605b',
        'previous_index_sha256': '0d7c50c850cd4e8fbed8c00f6f9f6e56eb54117000a908c9179f8a29b8e02cd0',
        'current_index_sha256': 'cf3c9b8be3950b6119b5ae549fe40107cd059b48f1db41be298735a664817c6a',
        'candidate_sha256': '04c043926177e3ba72288497dba613d5532a99c23c043733ab71635bd4b9bfce',
        'strings': 0,
        'names': ('Udall', 'Atlas'),
        # Each note stood after a reported value and now stands in the basis note beside it: the place or
        # clock, the value that stays, the note it loses, the basis note before, the sentence it gains
        # and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'place'),
             'Udall, Kansas',
             '; individual objects remain unlocated in Atlas.',
             'Attributed source wording, with no surveyed point or camera registration.',
             'Individual objects remain unlocated in Atlas.', 1),
        ),
        'recasts': (),
    }, {
        'previous_file': 'archive/udall-1955-a29df06f6815eb44950e.json',
        'previous_wire': '74232d613ff8d50dde692adc26b25e5a8c3fb87890bce95eb7988682fe67e325',
        'previous': 'a29df06f6815eb44950e44412dce21c263b9d4cb2603b46f64b2cbea4f9147c6',
        'current_file': 'archive/udall-1955-3a46214c304f4c51f3a1.json',
        'current_wire': '7fadca0adcbb9cb830077877d8ea81e6f0c99f198276b51ccb1a6e38535cf4da',
        'current': '3a46214c304f4c51f3a1561f101526466b05e38809671d6ab7c45c0738bdb712',
        'previous_history_file': 'archive/udall-1955-history-48554931b838348a6c6f.json',
        'previous_history_wire': '6e99276d849d3543caf00201963ac9803e0484969116afd20c691dd59c44605b',
        'history_file': 'archive/udall-1955-history-f7da25fd5223dcf06ff5.json',
        'history_wire': '307071f3de3c0076432606251e93ec6f9c1ed60c128bcd6facdca8cc32c87d18',
        'previous_index_sha256': 'cf3c9b8be3950b6119b5ae549fe40107cd059b48f1db41be298735a664817c6a',
        'current_index_sha256': '175dd7807a4c3b6684154463bc95b5170a073c488221f951d141cad769ddb99d',
        'candidate_sha256': 'f4076a14b557487b010ba176bf971972bcceb1b5b73781f56381bfbe21d48823',
        'strings': 12,
        'names': ('Blackwell',),
        # Review notes and notes on what was not reviewed.
        'prose_paths': (
            ('observations', '*', 'review'),
            ('media', '*', 'review'),
        ),
        # Each row gives the place or clock, the value that stays, the note it loses, the basis note before,
        # the sentence that note gains and how many rows hold it.
        'moved_notes': (
            (('media', '*', 'place'),
             'A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita.',
             ' This is attributed area wording, not a plotted warning polygon or explicit Blackwell receipt.',
             'Attributed document wording only, with no registered location, warning polygon or camera point.',
             'The forecast describes its area by five cities. It does not show that it was received in Blackwell.', 1),
        ),
        'recasts': (
            ('synchronized camera or appearance registration is claimed.',
             'synchronized camera, established historical time or camera position is claimed.', 8),
            ('No historical appearance registration or surface wind field is supplied.',
             'No historical view tied to a known time and camera position and no surface wind field is supplied.', 1),
            ('No wind arrows are fitted to the unregistered aftermath photograph.',
             'No wind arrows are fitted to the aftermath photograph, which has no established camera position.', 1),
            ('no time calibration and no spatial registration is claimed.',
             'no time calibration and no map position is claimed.', 1),
            ('No registered camera, independently synchronized optical observation,',
             'No camera tied to a known time and position, independently synchronized optical observation,', 1),
        ),
    }),
    'blackwell-1955': ({
        'previous_file': 'archive/blackwell-1955-de028afdf56eed787a3e.json',
        'previous_wire': '7c44f21d1f8279ec4e3988f167361a34db6612e5caab96300f72f2e5cd5f1030',
        'previous': 'de028afdf56eed787a3e666c7e3364acbd20bcda152dabf194f499ed99db55a5',
        'current_file': 'archive/blackwell-1955-730bdb2c3d4a4b825b70.json',
        'current_wire': 'b556ca45f4eada0027fbf8cd6f3386619f85b3dbbd872337e0b434c248dea062',
        'current': '730bdb2c3d4a4b825b70cc88448a20147713f98b3bdc1fff5464dcdf4544db6b',
        'previous_history_file': 'archive/blackwell-1955-history-63663155541cf8afb8d8.json',
        'previous_history_wire': '67b979389cfeb7d1958443660a8aad20f36e7eed443d50357b86afb5bb0e92fe',
        'history_file': 'archive/blackwell-1955-history-25653a34cc1603630466.json',
        'history_wire': 'f07fe18c4c3649ae86ae12934d18645d734d08cc038064c699d09cabe7f66058',
        'previous_index_sha256': 'bd5a9766a1e691b5803127a2bcdcd19054ae7f3cfdaac66517090cc7800f8662',
        'current_index_sha256': 'd0e6ec7bd42b3ccb3c0b9385b810855b5690e0f80c5a1180aa535cf3578ac7e7',
        'candidate_sha256': '8717950545806bcd12399145a024850890071dfcfdc86df9bf7f44e7391a5a8f',
        'strings': 11,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': ('Blackwell', 'NWS', 'Wichita', 'JPEG', 'SHA256'),
        # Only the rows of the two 1955 bulletins change, in step with the Udall edge. Its extra places are the
        # title, locator and revision of a source and the title, locator and review note of a media item.
        'prose_paths': (
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('sources', '*', 'title'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'title'),
        ),
        'recasts': (
            ('A broad severe-weather forecast and its later caption',
             'A broad severe weather forecast and its later caption', 2),
            ('NWS Wichita archive, Second Warning Issued link; complete 608 by 436 pixel image including the '
             'typewritten forecast and later archive caption. Issue, valid-period and caption broadcast labels are '
             'kept distinct.',
             'NWS Wichita archive, Second Warning Issued link. Complete 608 by 436 pixel image including the '
             'typewritten forecast and later archive caption. Issue, valid period and caption broadcast labels '
             'are kept distinct.', 2),
            ('Original JPEG SHA256 8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5; 76308 bytes.',
             'Original JPEG SHA256 8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5, 76308 '
             'bytes.', 1),
            ('Reproduced under the NWS default public-domain use policy at',
             'Reproduced under the NWS default public domain use policy at', 2),
            ('identifies a separate third-party credit or contrary rights notice.',
             'identifies a separate credit to a third party or a contrary rights notice.', 2),
            ('This item-specific basis does not clear unrelated newspaper scans.',
             'This basis, specific to this item, does not clear unrelated newspaper scans.', 2),
            ('across a large city-defined region and requests immediate broadcast. Its heading has May 25 and an '
             'overtyped 4.36 PM issue label; the forecast period is 4.30 PM to 10 PM.',
             'across a large region defined by cities, and requests immediate broadcast. Its heading has May '
             '25 and an overtyped 4.36 PM issue label. The forecast period is 4.30 PM to 10 PM.', 1),
            ('The city-defined area is not converted into a polygon or explicit Blackwell warning.',
             'The area defined by cities is not converted into a polygon or explicit Blackwell warning.', 1),
            ('No human warning-receipt study, time calibration or spatial registration is claimed.',
             'No human study of warning receipt, no time calibration and no spatial registration is claimed.', 2),
        ),
    }, {
        'previous_file': 'archive/blackwell-1955-730bdb2c3d4a4b825b70.json',
        'previous_wire': 'b556ca45f4eada0027fbf8cd6f3386619f85b3dbbd872337e0b434c248dea062',
        'previous': '730bdb2c3d4a4b825b70cc88448a20147713f98b3bdc1fff5464dcdf4544db6b',
        'current_file': 'archive/blackwell-1955-d80ed51936e78a547773.json',
        'current_wire': '17133007f31e0b15dc55bb3f8cc448b121bc2d3d9ab10cb21a73477ff43665b0',
        'current': 'd80ed51936e78a547773f6b675c97b0bf5c5d3d586930a7a7a5ed2204c032266',
        'previous_history_file': 'archive/blackwell-1955-history-25653a34cc1603630466.json',
        'previous_history_wire': 'f07fe18c4c3649ae86ae12934d18645d734d08cc038064c699d09cabe7f66058',
        'history_file': 'archive/blackwell-1955-history-739c91bbf9c0a4c2648d.json',
        'history_wire': '7f5b43ba30f1ba38c7450ee1ae70acd2d7e4844697165eaa38226b4c937b3721',
        'previous_index_sha256': 'd0e6ec7bd42b3ccb3c0b9385b810855b5690e0f80c5a1180aa535cf3578ac7e7',
        'current_index_sha256': 'cb1e1fe962263371aa099c626c2b10fcf39c2d6949283cd369788dfbb036abea',
        'candidate_sha256': 'c7a35fdf8c94c5ad2a125a1ec80bd7dff8a4b4cd07e22a114b6ea8e01f883b87',
        'strings': 81,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'Blackwell', 'Udall', 'Atlas', 'NWS', 'NOAA', 'NARA', 'UTC', 'PDF', 'OCR', 'HTML', 'AI', 'Tonkawa',
            'Winfield', 'Kansas', 'Missouri', 'Arkansas', 'Doug Speheger', 'Journal-Tribune', 'PD-USGov', 'SHA256',
            'SHA-256', 'Photo', 'FLORA58', 'Norman', 'Wichita', 'Em5HbYt0Fsk', 'CST', 'CDT', 'FY', 'Post', 'Bennett',
        ),
        # The first edge reached the two bulletins only. This one takes the compounds and semicolons
        # left in the museum's own words: locators, revisions, review notes, titles and one route label.
        'prose_paths': (
            ('routes', '*', 'label'),
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('sources', '*', 'title'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('observations', '*', 'title'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'unreviewed'),
            ('media', '*', 'title'),
        ),
        # Notes under a place, a time or a transformation record, which a visitor reads as prose:
        # ten place bases, one note on the precision of a time and four alt texts.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('observations', '*', 'time', 'capture', 'precision'),
            ('media', '*', 'place', 'basis'),
            ('media', '*', 'transformation', 'alt'),
        ),
        # The archive builds its own view of the event from this configuration file. Since the adapter
        # step, the file holds the place note and the review note in the words of this edge. The edge
        # names the file, and from this version the dossier names its new digest. The row gives the
        # file, its digest before and its digest after.
        'seed_files': (
            ('research/archive-dossiers.json',
             'fd176be458b5f7663cd11e20532b36bcc0cfc459ed46e94de15a20bf864512b4',
             '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0'),
        ),
        # The last phrase has a count of 0. It is a locator of an El Reno row in the configuration file,
        # which has one digest for all of its events.
        'recasts': (
            ('Photo 7, close-up of the Blackwell Tornado Memorial.',
             'Photo 7, a close view of the Blackwell Tornado Memorial.', 1),
            ('NWS Wichita archive, First Warning Issued link; complete surviving 609 by 409 pixel image.',
             'NWS Wichita archive, First Warning Issued link. Complete surviving 609 by 409 pixel image.', 2),
            ('Exact original publication identified by source card; inspection scope is recorded separately.',
             'Exact original publication identified by source card. Inspection scope is recorded separately.', 2),
            ('BLACKWELL, OKLAHOMA section, concluding debris-pattern paragraph.',
             'BLACKWELL, OKLAHOMA section, concluding paragraph on the debris pattern.', 1),
            ('BLACKWELL, OKLAHOMA, first two witness paragraphs; EIGHT MILES WEST OF ARKANSAS CITY, KANSAS, the '
             'Post and Bennett accounts and source comparison.',
             'BLACKWELL, OKLAHOMA, first two witness paragraphs. EIGHT MILES WEST OF ARKANSAS CITY, KANSAS, '
             'the Post and Bennett accounts and source comparison.', 1),
            ('Summary, building-survey paragraph; damage-map legend credits Doug Speheger (NWS/Norman) and May 29 '
             'and May 30, 1955 Blackwell Journal-Tribune editions.',
             'Summary, paragraph on the building survey. The legend of the damage map credits Doug Speheger '
             '(NWS/Norman) and May 29 and May 30, 1955 Blackwell Journal-Tribune editions.', 1),
            ('Photos of the Memorial Dedication on May 25, 2005; Photo 7, close-up of the memorial, credited NWS '
             'Norman.',
             'Photos of the Memorial Dedication on May 25, 2005. Photo 7, a close view of the memorial, '
             'credited NWS Norman.', 1),
            ('Exact original-publication video ID Em5HbYt0Fsk.',
             'Exact video ID of the original publication, Em5HbYt0Fsk.', 1),
            ('No human review, camera-clock verification or spatial registration is claimed.',
             'No human review, camera clock verification or spatial registration is claimed.', 2),
            ('Retained exhibit review; adapted without expanding inspection coverage.',
             'Retained exhibit review, adapted without expanding inspection coverage.', 2),
            ('No full-resolution pixel-by-pixel or human review is claimed.',
             'No pixel by pixel review at full resolution and no human review is claimed.', 1),
            ('Full video, audio, unsettled requested samples, camera-original files and historical registration.',
             'Full video, audio, unsettled requested samples, original camera files and historical '
             'registration.', 1),
            ('Retained original-caption and institutional-policy text qualification only. Complete-pixel inspection '
             'and reuse permission remain unestablished.',
             'Retained qualification of the original caption and institutional policy text only. Complete '
             'pixel inspection and reuse permission remain unestablished.', 2),
            ('Original-print coverage, original framing and digitization completeness were not established.',
             'Original framing, digitization completeness and coverage of the original print were not '
             'established.', 2),
            ('Current official HTML selected summary/table inspected; existing clocks, map and immutable '
             'predecessor retained.',
             'Current official HTML selected summary/table inspected. Existing clocks, map and immutable '
             'predecessor retained.', 1),
            ('Fresh inspection on October 15, 2026: official HTML summary and tornado table, selected parent-storm '
             'sequence and Tonkawa qualifier.',
             'Fresh inspection on October 15, 2026: official HTML summary and tornado table, selected parent '
             'storm sequence and Tonkawa qualifier.', 1),
            ('A severe-thunderstorm bulletin that names Blackwell',
             'A severe thunderstorm bulletin that names Blackwell', 2),
            ('An archive caption for railroad-yard damage',
             'An archive caption for railroad yard damage', 1),
            ('Read the power-system damage study',
             'Read the power system damage study', 1),
            ('Interior FY1955 annual report: Blackwell power-system study',
             'Interior FY1955 annual report: Blackwell power system study', 1),
            ('Accessed 2026-09-21; the selected witness sequence was rechecked in the identified retained October '
             '21 HTML during October 30, 2026 local time, not a newly recovered original edition.',
             'Accessed 2026-09-21. The selected witness sequence was rechecked in the identified retained '
             'October 21 HTML during October 30, 2026 local time, not a newly recovered original edition.', 1),
            ('Original hosted-image identity is retained in each media transformation record.',
             'The identity of the original hosted image is retained in each media transformation record.', 2),
            ('Original JPEG SHA256 c62b7be89218b8307f5c0dd78d4e37781623ea01dcc2ec9cf589fc270fa9a065; 75625 bytes.',
             'Original JPEG SHA256 c62b7be89218b8307f5c0dd78d4e37781623ea01dcc2ec9cf589fc270fa9a065, 75625 '
             'bytes.', 1),
            ('This identifies the inspected response version, not an original-print or historical hosting revision.',
             'This identifies the inspected response version, not a revision of the original print or a '
             'historical hosting revision.', 2),
            ('The file page associates the record with 25 May 1955; that date is not adopted as an exposure time.',
             'The file page associates the record with 25 May 1955. That date is not adopted as an exposure '
             'time.', 1),
            ('Original camera-file identity and complete edit lineage are unestablished. This is an enhanced '
             'aftermath edition with upscaling, noise reduction and AI-interpolated frames; not unchanged original '
             'storm-motion evidence.',
             'The identity of the original camera file and the complete edit lineage are unestablished. This '
             'is an enhanced aftermath edition with upscaling, noise reduction and frames interpolated by AI. '
             'It is not unchanged original evidence of storm motion.', 1),
            ('FY ended June 30, 1955; exact publication day unestablished.',
             'FY ended June 30, 1955. Exact publication day unestablished.', 1),
            ('Retained OCR response SHA-256 d8c64dc077c7b8ce9a83c0ada5309e6d870d4f52c477b26be7bf7f20241260ed; '
             '1007439 bytes',
             'Retained OCR response SHA-256 d8c64dc077c7b8ce9a83c0ada5309e6d870d4f52c477b26be7bf7f20241260ed, '
             '1007439 bytes', 1),
            ('Attributed document wording only; no registered location, warning polygon or camera point.',
             'Attributed document wording only, with no registered location, warning polygon or camera point.', 2),
            ('Source event association only; camera and feature coordinates remain unregistered.',
             'Source event association only. Camera and feature coordinates remain unregistered.', 2),
            ('Attributed source text only; no registered point.',
             'Attributed source text only, with no registered point.', 5),
            ('Attributed source wording; no surveyed point or camera registration.',
             'Attributed source wording, with no surveyed point or camera registration.', 1),
            ('Approximate source label; instrument time checks absent.',
             'Approximate source label. Instrument time checks absent.', 1),
            ('Historical map of eastern Blackwell with a street grid and red, blue and green damage contours; the '
             'complete legend credits the newspaper survey and Doug Speheger.',
             'Historical map of eastern Blackwell with a street grid and red, blue and green damage contours. '
             'The complete legend credits the newspaper survey and Doug Speheger.', 1),
            ('Typewritten severe-weather bulletin with a line extending the area to Blackwell, Winfield and '
             'eastward, followed by river information.',
             'Typewritten severe weather bulletin with a line extending the area to Blackwell, Winfield and '
             'eastward, followed by river information.', 1),
            ('Typewritten severe-weather forecast with an overtyped issue time and immediate-broadcast request, '
             'above a later caption dated May 25, 1955.',
             'Typewritten severe weather forecast with an overtyped issue time and a request for immediate '
             'broadcast, above a later caption dated May 25, 1955.', 1),
            ('Aerial black-and-white view of destroyed houses, debris-covered streets and damaged trees in '
             'Blackwell.',
             'Aerial black and white view of destroyed houses, damaged trees and streets covered in debris in '
             'Blackwell.', 1),
            ('The original event page credits Photo 7, the memorial close-up, to NWS Norman.',
             'The original event page credits Photo 7, the close view of the memorial, to NWS Norman.', 1),
            ('The damage-map legend credits the smoothed contours to Doug Speheger (NWS/Norman).',
             'The legend of the damage map credits the smoothed contours to Doug Speheger (NWS/Norman).', 1),
            ('Current provider of the historical weather-document images in its Udall archival collection.',
             'Current provider of the images of historical weather documents in its Udall archival collection.', 1),
            ('NARA is the archival provider; the individual photographer is unidentified.',
             'NARA is the archival provider. The individual photographer is unidentified.', 1),
            ('Its close-up photograph shows the memorial inscription and flowers.',
             'Its photograph, a close view, shows the memorial inscription and flowers.', 1),
            ('The document reports morning thunderstorms and rain amounts, explicitly adds Blackwell to Winfield '
             'and areas eastward to a severe-thunderstorm area, and reports an Arkansas River observation at 11.15 '
             'AM.',
             'The document reports morning thunderstorms and rain amounts, explicitly adds Blackwell to '
             'Winfield and areas eastward to a severe thunderstorm area, and reports an Arkansas River '
             'observation at 11.15 AM.', 1),
            ('Its upper annotation identifies the storm date and a night-time label, while the photographic scene '
             'is daylight.',
             'Its upper annotation identifies the storm date and a nighttime label, while the photographic '
             'scene is daylight.', 1),
            ('The railroad-yard, Blackwell and May 25, 1955 associations come from the archive caption.',
             'The associations with a railroad yard, Blackwell and May 25, 1955 come from the archive caption.', 1),
            ('The fire-response, Blackwell and May 25, 1955 associations come from the archive caption.',
             'The associations with a fire response, Blackwell and May 25, 1955 come from the archive caption.', 1),
            ('Southwestern Power Administration supplied engineering services to study electric-distribution damage '
             'and estimate temporary-repair costs.',
             'Southwestern Power Administration supplied engineering services to study damage to electric '
             'distribution and estimate the costs of temporary repair.', 1),
            ('A north-side account describes quiet, a roar and a return to shelter.',
             'An account from the north side describes quiet, a roar and a return to shelter.', 1),
            ('Farther north near Arkansas City, accounts put brief quiet between two strong-wind episodes, with '
             'damage before the lull in one and after it in another.',
             'Farther north near Arkansas City, accounts put brief quiet between two episodes of strong wind, '
             'with damage before the lull in one and after it in another.', 1),
            ('The noon ending cannot be assigned to the later Blackwell-area addition.',
             'The noon ending cannot be assigned to the later addition of the Blackwell area.', 1),
            ('The camera, street-level coordinates, individual failure times and photographer remain unregistered.',
             'The camera, street level coordinates, individual failure times and photographer remain '
             'unregistered.', 1),
            ('Camera calibration, physical size, continuity, structure-failure order and historical appearance '
             'registration remain unestablished.',
             'Camera calibration, physical size, continuity, historical appearance registration and the order '
             'of structure failures remain unestablished.', 1),
            ('The whole returned JPEG was inspected, but complete original-print coverage remains unknown.',
             'The whole returned JPEG was inspected, but complete coverage of the original print remains '
             'unknown.', 2),
            ('Parent-storm continuity does not make Blackwell and Udall one continuous funnel.',
             'Continuity of the parent storm does not make Blackwell and Udall one continuous funnel.', 1),
            ('The passage gives no resulting estimate, outage duration, repair-completion date or damage map.',
             'The passage gives no resulting estimate, outage duration, repair completion date or damage map.', 1),
            ('They establish no pressure-defined eye, safe interval, precise diameter or calibrated UTC. Original '
             'source-clock disagreements remain unresolved.',
             'They establish no safe interval, precise diameter, calibrated UTC or eye defined by pressure. '
             'Original source clock disagreements remain unresolved.', 1),
            ('Complete original-print coverage remains unknown.',
             'Complete coverage of the original print remains unknown.', 2),
            ('Ordinary watch-page access and exact playable metadata inspected October 12, 2026.',
             'Ordinary watch page access and exact playable metadata inspected October 12, 2026.', 1),
            ('Further seeks timed out; no challenge or access control was bypassed.',
             'Further seeks timed out. No challenge or access control was bypassed.', 1),
            ('The selected power-system passage agrees with the earlier OCR account. The complete 456-page report '
             'and original engineering study have not been reviewed.',
             'The selected passage on the power system agrees with the earlier OCR account. The complete '
             'report of 456 pages and the original engineering study have not been reviewed.', 1),
            ('No report page, map or cited third-party work is republished.',
             'No report page, map or cited third party work is republished.', 1),
            ('NWS government-material policy permits reuse except separately credited third-party material. The '
             'NWS-authored map is preserved unchanged with its newspaper lineage.',
             'NWS policy on government material permits reuse except separately credited third party material. '
             'The map authored by NWS is preserved unchanged with its newspaper lineage.', 1),
            ('Original photograph credited NWS Norman, without a third-party copyright annotation.',
             'Original photograph credited NWS Norman, without a third party copyright annotation.', 1),
            ('Image-hosting, derivative and repository-deposit permission not established. Legacy archive policy '
             'requires specified-use approval; current policy requires rights-holder permission and credit.',
             'Image hosting, derivative and repository deposit permission not established. Legacy archive '
             'policy requires approval for a specified use. Current policy requires permission of the rights '
             'holder and credit.', 2),
            ('The item supplied through the NARA/Commons cooperation lists PD-USGov, attributing federal '
             'official-duty work.',
             'The item supplied through the NARA/Commons cooperation lists PD-USGov, attributing federal work '
             'done as an official duty.', 1),
            ('Individual photographer and exact capture time are unestablished; no blanket government-hosted-image '
             'permission is inferred.',
             'Individual photographer and exact capture time are unestablished. No blanket permission for '
             'images hosted by the government is inferred.', 1),
            ('Copyright remains with its owners; this is not a republishing license.',
             'Copyright remains with its owners. This is not a republishing license.', 1),
            ('Atlas supplies attributed paraphrase and source links, with no report-page image hosted.',
             'Atlas supplies attributed paraphrase and source links, with no image of a report page hosted.', 1),
            ('Section 2, printed pages 2658 to 2659; Figure 4 panels a to c, page 2664; Figure 9 panels a to c, '
             'page 2672; Figure 11 panels a to c, page 2677.',
             'Section 2, printed pages 2658 to 2659. Figure 4 panels a to c, page 2664. Figure 9 panels a to '
             'c, page 2672. Figure 11 panels a to c, page 2677.', 0),
        ),
    }, {
        'previous_file': 'archive/blackwell-1955-d80ed51936e78a547773.json',
        'previous_wire': '17133007f31e0b15dc55bb3f8cc448b121bc2d3d9ab10cb21a73477ff43665b0',
        'previous': 'd80ed51936e78a547773f6b675c97b0bf5c5d3d586930a7a7a5ed2204c032266',
        'current_file': 'archive/blackwell-1955-27618bc8d5a5bfd1ff7e.json',
        'current_wire': '3a0bdba412806a86fa371ecbbb68a51cfcf5a8397dd66a08c33b2a564418c1b5',
        'current': '27618bc8d5a5bfd1ff7e3a11e61569cd339f60c66b91ca2b30c43249df7d3d53',
        'previous_history_file': 'archive/blackwell-1955-history-739c91bbf9c0a4c2648d.json',
        'previous_history_wire': '7f5b43ba30f1ba38c7450ee1ae70acd2d7e4844697165eaa38226b4c937b3721',
        'history_file': 'archive/blackwell-1955-history-c08df3a342fc60291d4a.json',
        'history_wire': 'de8b0197ae230b5fe0bdc3a1adce7c8e7a6084b76971d575689a14dad423c16f',
        'previous_index_sha256': 'cb1e1fe962263371aa099c626c2b10fcf39c2d6949283cd369788dfbb036abea',
        'current_index_sha256': '439510f487ffc511c616013640e16fd9821dd025afb0f42d086f8369f32655cc',
        'candidate_sha256': '19a92e2a615947b947a7f481929acaf42d0c2c918e0be611c568a2799fa53ad9',
        # No sentence of the dossier changes, and the edge names no phrase.
        'strings': 0,
        'recasts': (),
        # The dossier listed the whole configuration file and lists its own entry of it from here on.
        # The row gives the file, the digest the dossier listed, the entry and its digest.
        'input_parts': (
            ('research/archive-dossiers.json',
             '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0',
             'research/archive-dossiers.json#blackwell-1955',
             '8e97ae1e91828ccc5f22bb552aad949f3124026607b9c13a17d145654c765a6b'),
        ),
    }, {
        'previous_file': 'archive/blackwell-1955-27618bc8d5a5bfd1ff7e.json',
        'previous_wire': '3a0bdba412806a86fa371ecbbb68a51cfcf5a8397dd66a08c33b2a564418c1b5',
        'previous': '27618bc8d5a5bfd1ff7e3a11e61569cd339f60c66b91ca2b30c43249df7d3d53',
        'current_file': 'archive/blackwell-1955-61bddac200024e4f99a2.json',
        'current_wire': '5df8e968082d3811b07160730c5fc13d3643799d1fc417e1c0e0c5ac89c43d6a',
        'current': '61bddac200024e4f99a2de3ef7b620e3faebe574537704a2e020f9027d6f9338',
        'previous_history_file': 'archive/blackwell-1955-history-c08df3a342fc60291d4a.json',
        'previous_history_wire': 'de8b0197ae230b5fe0bdc3a1adce7c8e7a6084b76971d575689a14dad423c16f',
        'history_file': 'archive/blackwell-1955-history-bb993cb9350805e31c79.json',
        'history_wire': 'f8a7768785df6cac76f88797456bbfcb9c0565c3d21ac22d7f00876ac0a8d986',
        'previous_index_sha256': '439510f487ffc511c616013640e16fd9821dd025afb0f42d086f8369f32655cc',
        'current_index_sha256': '30624e9039ee685e5c6a294471c13f7865bc346a1cc1afe504cb06a5b91f1b9f',
        'candidate_sha256': 'd2aa81a054552e2eee83d7f0de9fecc151173a6cb673da18762e3c839d6b7c00',
        'strings': 1,
        'names': ('Blackwell', 'Kay County', 'NWS', 'NCEI'),
        # The notes that say why a source record belongs to the event. The catalogue repeats them.
        'recasts': (
            ('County segment length remains 19.6 miles; it is not replaced by the whole-track length.',
             'County segment length remains 19.6 miles and is not replaced by the length of the whole track.', 1),
        ),
    }, {
        'previous_file': 'archive/blackwell-1955-61bddac200024e4f99a2.json',
        'previous_wire': '5df8e968082d3811b07160730c5fc13d3643799d1fc417e1c0e0c5ac89c43d6a',
        'previous': '61bddac200024e4f99a2de3ef7b620e3faebe574537704a2e020f9027d6f9338',
        'current_file': 'archive/blackwell-1955-d31f14fab5cb21d616f1.json',
        'current_wire': '577ac7da990c3ecffc640030a575c85294545e4f6c39013b8d3b9b3e97dd925a',
        'current': 'd31f14fab5cb21d616f1f8df9318c2099a8bf4aabc26f76d8b16d8997e495a35',
        'previous_history_file': 'archive/blackwell-1955-history-bb993cb9350805e31c79.json',
        'previous_history_wire': 'f8a7768785df6cac76f88797456bbfcb9c0565c3d21ac22d7f00876ac0a8d986',
        'history_file': 'archive/blackwell-1955-history-04126d056b1d1b7f9681.json',
        'history_wire': '8faa40e7f36410783a022da71b3cdde41e51bb49fe52ff80af3c037c130250e9',
        'previous_index_sha256': '30624e9039ee685e5c6a294471c13f7865bc346a1cc1afe504cb06a5b91f1b9f',
        'current_index_sha256': 'e6bdacf28295ff352b31157ebc8ce269ad17297a58fc069630e4d8acd660e888',
        'candidate_sha256': 'd5b773fc741bd0a6b4b805db4daccbcced1d24246673e394be6b5b83b808d2b0',
        'strings': 0,
        'names': ('Tonkawa', 'Atlas'),
        # Each note stood after a reported value and now stands in the basis note beside it: the place or
        # clock, the value that stays, the note it loses, the basis note before, the sentence it gains
        # and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'place'),
             'Barograph at Tonkawa; a funnel was reported about one mile east of town.',
             ' The instrument site is not placed at that funnel location.',
             'Attributed report wording only. No station, funnel, camera or building coordinate is registered.',
             'The instrument site is not placed at the reported funnel location.', 1),
        ),
        'recasts': (),
    }, {
        'previous_file': 'archive/blackwell-1955-d31f14fab5cb21d616f1.json',
        'previous_wire': '577ac7da990c3ecffc640030a575c85294545e4f6c39013b8d3b9b3e97dd925a',
        'previous': 'd31f14fab5cb21d616f1f8df9318c2099a8bf4aabc26f76d8b16d8997e495a35',
        'current_file': 'archive/blackwell-1955-b8123e9a745430bc5b49.json',
        'current_wire': 'f1c8ca1d16974fe54e82dbcd3c287e8abb790224ac321f81d4f26301eac1172d',
        'current': 'b8123e9a745430bc5b49fe4780eb804de813b358759ff9a6e0cdd333abdf2157',
        'previous_history_file': 'archive/blackwell-1955-history-04126d056b1d1b7f9681.json',
        'previous_history_wire': '8faa40e7f36410783a022da71b3cdde41e51bb49fe52ff80af3c037c130250e9',
        'history_file': 'archive/blackwell-1955-history-4e233bb677430253a227.json',
        'history_wire': '0bed2adfe1a901f20a899cc81a489cf10bd7ffd1552fc5258818e325e7e0e725',
        'previous_index_sha256': 'e6bdacf28295ff352b31157ebc8ce269ad17297a58fc069630e4d8acd660e888',
        'current_index_sha256': 'b5ccc422a134874f39b9c9b83572251f3e2bdc35f4cb119cb33519d7ba3c8812',
        'candidate_sha256': '97f70fbbe9de89801305e3442da3875d6ec6691cde660130db20b9f24d2d4710',
        'strings': 16,
        'names': ('Blackwell',),
        # Review notes and notes on what was not reviewed.
        'prose_paths': (
            ('observations', '*', 'review'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'unreviewed'),
        ),
        # Each row gives the place or clock, the value that stays, the note it loses, the basis note before,
        # the sentence that note gains and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'place'),
             'Norman forecast area.',
             ' Methods for the historical listing linked by the Blackwell event page.',
             'Scope of the source methods only. No event, camera or subject location is registered.',
             'The report gives the methods of the historical listing that the Blackwell event page links.', 1),
            (('observations', '*', 'place'),
             'Blackwell, west and east of the path as described by the report.',
             ' Individual trees and buildings are not located.',
             'Qualitative source description only. No historical geometry or map coordinate is registered.',
             'The report describes trees to the west and to the east of the center of the path. Individual trees '
             'and buildings are not located.', 1),
            (('observations', '*', 'time', 'event'),
             'After the May 25, 1955 tornado.',
             ' The study date is not supplied.',
             None,
             'The report says that the study followed the tornado. It gives no date for the study.', 1),
            (('media', '*', 'place'),
             'Blackwell to Winfield and eastward, explicitly named in the area extension.',
             ' No coordinates or polygon are derived.',
             'Attributed document wording only, with no registered location, warning polygon or camera point.',
             'The message adds this area to its warning. No coordinates are derived.', 1),
            (('media', '*', 'place'),
             'A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita.',
             ' This is attributed area wording, not a plotted warning polygon or explicit Blackwell receipt.',
             'Attributed document wording only, with no registered location, warning polygon or camera point.',
             'The forecast describes its area by five cities. It does not show that it was received in Blackwell.', 1),
        ),
        'recasts': (
            ('and no new track or coordinates are registered.',
             'and no new track or coordinates are assigned.', 1),
            ('clock calibration or spatial registration is claimed.',
             'clock calibration or map position is claimed.', 2),
            ('Event association is not camera registration or surveyed damage.',
             'Event association does not establish a camera position or surveyed damage.', 2),
            ('surveyed damage or a registered historical view.',
             'surveyed damage or a historical view tied to a known time and camera position.', 2),
            ('No new human review, historical registration or image reuse permission is claimed.',
             'No new human review, established historical time, camera position or image reuse permission is '
             'claimed.', 2),
            ('no time calibration and no spatial registration is claimed.',
             'no time calibration and no map position is claimed.', 2),
            ('The camera, street level coordinates, individual failure times and photographer remain unregistered.',
             'The camera position, street level coordinates, individual failure times and photographer have not '
             'been established.', 1),
            ('The report describes trees west of the Blackwell path blown eastward',
             'The report describes trees west of the center of the Blackwell path blown eastward', 1),
            ('continuity, historical appearance registration and the order of structure failures remain '
             'unestablished.',
             'continuity, the historical time and camera position, and the order of structure failures remain '
             'unestablished.', 1),
            ('original camera files and historical registration.',
             'original camera files, and the historical time and camera position.', 1),
            ('No interval of historically registered visual appearance is published.',
             'No interval of visual appearance tied to a known time and camera position is published.', 1),
        ),
    }),
    'joplin-2011': ({
        'previous_file': 'archive/joplin-2011-bbea762ba1a842484b4f.json',
        'previous_wire': 'b9eabfcd3d794e438f7c43d5bc8618ce04685aa24bf0bf4c0dff2b2ec604f5a0',
        'previous': 'bbea762ba1a842484b4fd887ec830a1bc897ed5d8e5f5a75ffcf1ebae080ebc7',
        'current_file': 'archive/joplin-2011-c580b983243cd30eee54.json',
        'current_wire': 'a8cabeec87bd10cb2e5bfb1106827c040b0faf5b7c3a3e505aa0bd1ef1055a88',
        'current': 'c580b983243cd30eee54e1164aa393d29aca6d0b33d88e60140273779b16d8a1',
        'previous_history_file': 'archive/joplin-2011-history-2d379396a30a776dda4a.json',
        'previous_history_wire': '607ae3a158994608cf0ff9980c6f444f99672c1d7517390bb840bdfb5a07f854',
        'history_file': 'archive/joplin-2011-history-6609f94a7514863a90a2.json',
        'history_wire': 'cf57523e6b8429e63ef2dbaec4d1b49bb6c6c91e3b8e48cf25932d0d1b21ec8c',
        'previous_index_sha256': '5b3d7001f54f1eec8928408fe7ec7455e4f63b268350f5267c0384646acf9cdc',
        'current_index_sha256': 'fa9a97681f241c89c9000b1ba54c27d018b7f9ca690ad728a8c748c1a32f3fbc',
        'candidate_sha256': 'e19480d81cdbb0f9b214b02197049d93edf10e72a4874dd51032509dc2a34bed',
        'strings': 176,
        # Names of this event that a replacement has to carry over, besides the shared ones.
        'names': (
            'Joplin', 'Atlas', 'NWS', 'NOAA', 'NIST', 'NCEI', 'NASA', 'USACE', 'FEMA', 'DVIDS', 'ASTER', 'UTC',
            'PDF', 'HTML', 'CSV', 'SHA256', 'SHA-256', 'Commons', 'StoryMap', 'Mercy', 'Barbe', 'Walden', 'Jasper',
            'Newton', 'Daniel Friskey', 'EF4', 'EF5', 'CST-6', 'ICC 500', 'PD-US-NOAA-NWS', 'CC0 1.0', 'GeoEye',
            'Pictometry', 'PMCID', 'PMC6179717', 'PMID22860277', 'wuU-nFuIZN4', 'Behavioral Health Unit',
            'Government Publishing Office', 'PUBLIC DOMAIN', 'US Government', 'United States', 'Missouri Medicine',
            'Schifferdecker', 'KXXgtHdF_en4ssVYWzmEc', 'szDSBShpJu2viH3LcSxFJ', 'n-rqrZkA', 'r-i9Qn1h', 'n-LgSNwt',
            'r-p5Yzjt', 'NFPA', 'VIRIN', 'IP',
        ),
        # Locators, revisions, review notes and titles, which the museum wrote and a visitor reads.
        'prose_paths': (
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('sources', '*', 'title'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('observations', '*', 'title'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'coverage'),
            ('media', '*', 'review', 'unreviewed'),
        ),
        # Notes under a place, a time or a transformation record, which a visitor reads as prose:
        # 16 place bases, three bases of an event time, three publication notes and five alt texts.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('observations', '*', 'time', 'event', 'basis'),
            ('observations', '*', 'time', 'publication'),
            ('media', '*', 'place', 'basis'),
            ('media', '*', 'time', 'publication'),
            ('media', '*', 'transformation', 'alt'),
        ),
        # Two of the three files the archive builds its own view of the event from. The configuration file
        # changed in the adapter step, in its El Reno and Blackwell parts, and this version names its
        # new digest. The chronology of the exhibit changes with this edge. Each row gives the file,
        # its digest before and its digest after.
        'seed_files': (
            ('research/archive-dossiers.json',
             'fd176be458b5f7663cd11e20532b36bcc0cfc459ed46e94de15a20bf864512b4',
             '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0'),
            ('exhibits/joplin-2011/chronology.json',
             '06ce11dc9da3135727378abe30cd5f6e294f25647e49b38ede889737c36e2b88',
             '7831098e6022d9bb24a763c654925d1d06d5adfc1205adf6f3d0302bf9a0968a'),
        ),
        # The last three phrases have a count of 0. The first of them is a locator of an El Reno row in the
        # configuration file, which has one digest for all of its events. The other two are notes of the
        # chronology that the dossier does not repeat.
        'recasts': (
            ('It does not predict a future street-level track.',
             'It does not predict a future track at street level.', 1),
            ('A three-minute siren alert sounds for Jasper County and Joplin.',
             'A three minute siren alert sounds for Jasper County and Joplin.', 1),
            ('A second three-minute alert sounds.',
             'A second three minute alert sounds.', 1),
            ('This combined report entry does not supply a separate building-impact clock or an instantaneous wind '
             'field.',
             'This combined report entry does not supply a separate building impact clock or an instantaneous '
             'wind field.', 1),
            ('Attributed source text only; no registered point.',
             'Attributed source text only, with no registered point.', 13),
            ('Retained exhibit review; adapted without expanding inspection coverage.',
             'Retained exhibit review, adapted without expanding inspection coverage.', 7),
            ('Quality assurance during FEMA-assigned debris removal',
             'Quality assurance during debris removal assigned by FEMA', 1),
            ("Provider-reported openings in Mercy's history",
             "Openings reported by the provider in Mercy's history", 1),
            ('School-campus shelter provisions in the 2018 code editions',
             'School campus shelter provisions in the 2018 code editions', 1),
            ('Two reported whole-track lengths',
             'Two reported lengths of the whole track', 1),
            ('NIST retrospective: warning interpretation and rain-obscured visibility',
             'NIST retrospective: warning interpretation and visibility obscured by rain', 1),
            ('Complete Commons original frame, retained privately, with the public full-frame 1280 by 569 pixel '
             'display derivative.',
             'Complete Commons original frame, retained privately, with the public 1280 by 569 pixel display '
             'derivative of the full frame.', 1),
            ('Complete returned 1000 by 716 public display preview; exact retained response bytes. This is not the '
             'full-resolution original.',
             'Complete returned 1000 by 716 public display preview, exact retained response bytes. This is not '
             'the full resolution original.', 1),
            ('Complete linked source display: [1606, 1606]; primary page download link. Not raw instrument data.',
             'Complete linked source display: [1606, 1606]. Primary page download link. Not raw instrument '
             'data.', 1),
            ('Exact original publication identified by source card; inspection scope is recorded separately.',
             'Exact original publication identified by source card. Inspection scope is recorded separately.', 1),
            ('Complete selected agency resource szDSBShpJu2viH3LcSxFJ.jpeg; image node n-rqrZkA, resource r-i9Qn1h.',
             'Complete selected agency resource szDSBShpJu2viH3LcSxFJ.jpeg. Image node n-rqrZkA, resource '
             'r-i9Qn1h.', 1),
            ('Complete selected agency resource KXXgtHdF_en4ssVYWzmEc.jpeg; image node n-LgSNwt, resource r-p5Yzjt.',
             'Complete selected agency resource KXXgtHdF_en4ssVYWzmEc.jpeg. Image node n-LgSNwt, resource '
             'r-p5Yzjt.', 1),
            ('Section 3.3.2.1, printed page 210 (PDF page 274); Figure 3-123, printed page 211 (PDF page 275).',
             'Section 3.3.2.1, printed page 210 (PDF page 274). Figure 3-123, printed page 211 (PDF page 275).', 1),
            ('Section 3.3.2.2, printed pages 210 and 213 (PDF pages 274 and 277); Figure 3-124, printed page 212 '
             '(PDF page 276).',
             'Section 3.3.2.2, printed pages 210 and 213 (PDF pages 274 and 277). Figure 3-124, printed page '
             '212 (PDF page 276).', 1),
            ('paragraph following the successive-sirens discussion.',
             'paragraph following the discussion of successive sirens.', 1),
            ('component services and the Walden modular opening; journal pages 172 to 174.',
             'component services and the Walden modular opening, journal pages 172 to 174.', 2),
            ('narratives and shared endpoint/time boundaries; episode 49972.',
             'narratives and shared endpoint/time boundaries. Episode 49972.', 1),
            ('Jasper event 296617 narrative; compare NWS July 2011 assessment, printed page 1, source '
             'nws-assessment.',
             'Jasper event 296617 narrative. Compare NWS July 2011 assessment, printed page 1, source '
             'nws-assessment.', 1),
            ('final Newton event 296620 begin/end; source zone CST-6.',
             'final Newton event 296620 begin/end. Source zone CST-6.', 1),
            ('Siren-response finding and methods: printed pages',
             'Siren response finding and methods: printed pages', 1),
            ('First-siren distinction: Section 3, printed page 13',
             'First siren distinction: Section 3, printed page 13', 1),
            ('Sections 3.3.2.1 and 3.3.2.2, printed pages 210 to 213 (PDF pages 274 to 277); Figures 3-123 and '
             '3-124.',
             'Sections 3.3.2.1 and 3.3.2.2, printed pages 210 to 213 (PDF pages 274 to 277). Figures 3-123 and '
             '3-124.', 1),
            ('Opening survivor-interview photograph, its NIST credit',
             'Opening photograph of a survivor interview, its NIST credit', 1),
            ('Section 3.2.1.1, printed pages 96 to 99 (PDF pages 160 to 163); Figures 3-9, 3-10 and 3-11. '
             'Source-specific copyright statement: PDF page 4.',
             'Section 3.2.1.1, printed pages 96 to 99 (PDF pages 160 to 163). Figures 3-9, 3-10 and 3-11. '
             'Copyright statement specific to the source: PDF page 4.', 1),
            ('Section 2.2, printed page 28 (PDF page 92); complete Figure 2-7 and caption, printed page 29 (PDF '
             'page 93); Section 2.3.1, printed page 30 (PDF page 94). Report-specific rights: PDF page 4.',
             'Section 2.2, printed page 28 (PDF page 92). Complete Figure 2-7 and caption, printed page 29 '
             '(PDF page 93). Section 2.3.1, printed page 30 (PDF page 94). Rights specific to the report: PDF '
             'page 4.', 1),
            ('File history and structured-data inception.',
             'File history and structured data inception.', 1),
            ('successive sirens, northern-storm news coverage and rain-obscured visual confirmation.',
             'successive sirens, northern storm news coverage and visual confirmation obscured by rain.', 1),
            ('caption, Image Info, item-specific PUBLIC DOMAIN notice and exposed public display preview.',
             "caption, Image Info, the item's own PUBLIC DOMAIN notice and exposed public display preview.", 1),
            ('policy sections on historical/newsworthy use, non-endorsement and separate rights.',
             'policy sections on historical/newsworthy use, nonendorsement and separate rights.', 1),
            ('download link and current source-page date labels; complete linked returned display inspected October '
             '7, 2026 UTC.',
             'download link and current date labels of the source page. Complete linked returned display '
             'inspected October 7, 2026 UTC.', 1),
            ('Exact original-publication video ID wuU-nFuIZN4.',
             'Exact video ID of the original publication, wuU-nFuIZN4.', 1),
            ('2011 source revision c20260323; episode 49972; event IDs 296616, 296617 and 296620; CSV records '
             '37525, 37526 and 37530.',
             '2011 source revision c20260323, episode 49972. Event IDs 296616, 296617 and 296620. CSV records '
             '37525, 37526 and 37530.', 1),
            ('No human review, camera-clock verification or spatial registration is claimed.',
             'No human review, camera clock verification or spatial registration is claimed.', 1),
            ('The image and source-specific rights statement were inspected separately from inferred failure '
             'mechanisms.',
             'The image and the rights statement specific to the source were inspected separately from '
             'inferred failure mechanisms.', 2),
            ('No full-report review or new historical registration is claimed.',
             'No review of the full report and no new historical registration is claimed.', 1),
            ('The complete figure and adjacent measurement-limit passages were visually inspected. Source-reported '
             'labels and interpretations stay attributed. No raw-radar, near-surface wind, optical calibration or '
             'full-report verification is claimed.',
             'The complete figure and the adjacent passages on measurement limits were visually inspected. '
             'Labels and interpretations reported by the source stay attributed. No verification of raw radar, '
             'wind near the surface, optical calibration or the full report is claimed.', 1),
            ('Primary metadata, item-specific rights assertion and current policy reviewed October 6, 2026.',
             "Primary metadata, the item's own rights assertion and current policy reviewed October 6, 2026.", 2),
            ('Visible damage is an image observation; the refuge and hospital-function findings remain attributed '
             'to NIST. Reuse was separately qualified on the selected agency-declared basis.',
             'Visible damage is an image observation. The findings on refuge and hospital function remain '
             'attributed to NIST. Reuse was separately qualified on the selected basis the agency declares.', 2),
            ('The opening title identifies May 22, 2011/Joplin; the later sample shows',
             'The opening title identifies May 22, 2011/Joplin. The later sample shows', 2),
            ('Full video, audio, unsettled requested samples, camera-original files and historical registration.',
             'Full video, audio, unsettled requested samples, original camera files and historical '
             'registration.', 1),
            ('mortality explanation or response-clock registration is claimed.',
             'mortality explanation or response clock registration is claimed.', 1),
            ('mortality explanation or alert-clock registration is claimed.',
             'mortality explanation or alert clock registration is claimed.', 1),
            ('This source review does not establish independent provider-record, interview, clinical or historical '
             'reconstruction validation.',
             'This source review does not establish independent provider record, interview, clinical or '
             'historical reconstruction validation.', 4),
            ('Text-only qualification, not PDF/image inspection, independent service audit or integrated release '
             'acceptance.',
             'Qualification of text only, not PDF/image inspection, independent service audit or integrated '
             'release acceptance.', 2),
            ('The code texts, local ordinances and individual-building compliance were not reviewed.',
             'The code texts, local ordinances and the compliance of individual buildings were not reviewed.', 1),
            ('This source reports later changes; it does not replace the original school-case findings or their '
             'missing occupancy and selection evidence.',
             'This source reports later changes. It does not replace the original school case findings or '
             'their missing occupancy and selection evidence.', 1),
            ('No new human review, raw-data import or physical reconstruction.',
             'No new human review, raw data import or physical reconstruction.', 3),
            ('Government Publishing Office copy retrieved 2026-09-30T09:21:08.562665+00:00; original PDF SHA-256',
             'Government Publishing Office copy retrieved 2026-09-30T09:21:08.562665+00:00. Original PDF '
             'SHA-256', 1),
            ('Original hosted-image identity is retained in each media transformation record.',
             'The identity of the original hosted image is retained in each media transformation record.', 1),
            ('Retained Government Publishing Office copy acquired September 30, 2026 UTC; PDF SHA-256',
             'Retained Government Publishing Office copy acquired September 30, 2026 UTC. PDF SHA-256', 2),
            ('No retained raw HTML identity or full-original byte identity is claimed.',
             'No retained raw HTML identity and no byte identity of the full original is claimed.', 1),
            ('67d01b39991050aa409f8e5ff24156873b6ff6342b072be83bd986455c1ec0f0;',
             '67d01b39991050aa409f8e5ff24156873b6ff6342b072be83bd986455c1ec0f0.', 1),
            ('May 31, 2011 article; page reports June 12, 2026 as its later update, not the image acquisition.',
             'May 31, 2011 article. The page reports June 12, 2026 as its later update, not the image '
             'acquisition.', 2),
            ('Missouri Medicine 109(3):172-174; PMCID PMC6179717, PMID22860277.',
             'Missouri Medicine 109(3):172-174, PMCID PMC6179717, PMID22860277.', 1),
            ('Original camera-file identity and complete edit lineage are unestablished.',
             'The identity of the original camera file and the complete edit lineage are unestablished.', 1),
            ('df78c412cad3084025e47bd5a9873640f3d39bf55d62d747a09003d3128b313b; source data SHA256',
             'df78c412cad3084025e47bd5a9873640f3d39bf55d62d747a09003d3128b313b. Source data SHA256', 1),
            ('8c28031659db5d046b78eb1b510cbeb8a794855c385e52556a48afb1015f19ae; High School JPEG SHA256',
             '8c28031659db5d046b78eb1b510cbeb8a794855c385e52556a48afb1015f19ae. High School JPEG SHA256', 1),
            ('labels do not establish item exposure or first-publication times.',
             'labels do not establish times of item exposure or first publication.', 1),
            ('5cb4fa5773233d9fc7003c5bcda86d0e8416c45516722366ada21656ec8d8981; 96797 bytes,',
             '5cb4fa5773233d9fc7003c5bcda86d0e8416c45516722366ada21656ec8d8981, 96797 bytes,', 1),
            ('be3b40cd098a879be12c2c3e614700560bd537e6178bba8b1aaf099f665dda40; retrieved September 20, 2026.',
             'be3b40cd098a879be12c2c3e614700560bd537e6178bba8b1aaf099f665dda40, retrieved September 20, 2026.', 1),
            ('Source event association only; camera and feature coordinates remain unregistered.',
             'Source event association only. Camera and feature coordinates remain unregistered.', 1),
            ('This names the depicted building, not the camera position; no tour pin is assigned as a viewpoint.',
             'This names the depicted building, not the camera position. No tour pin is assigned as a '
             'viewpoint.', 2),
            ('Report investigation scope; no building failure time registered.',
             'Report investigation scope, with no building failure time registered.', 2),
            ('Source standard-time labels with an explicit civil daylight-time conversion; accuracy unestablished.',
             'Source labels in standard time with an explicit conversion to civil daylight time. Accuracy '
             'unestablished.', 1),
            ('NIST page last updated July 14, 2023; created July 6, 2016.',
             'NIST page last updated July 14, 2023, created July 6, 2016.', 2),
            ('Two people stand amid broken timber and damaged household fixtures; NIST identifies the scene as a '
             'team member interviewing a tornado survivor.',
             'Two people stand amid broken timber and damaged household fixtures. NIST identifies the scene as '
             'a team member interviewing a tornado survivor.', 1),
            ('North-facing side of a hospital tower after the tornado, with many damaged windows and roof-level '
             'structures,',
             'North side of a hospital tower after the tornado, with many damaged windows and roof level '
             'structures,', 1),
            ('NIST arrows and a hook-echo label mark the 2248 UTC pair.',
             'NIST arrows and a hook echo label mark the 2248 UTC pair.', 1),
            ('Two people in hard hats and high-visibility clothing working with papers beside a street,',
             'Two people in hard hats and high visibility clothing working with papers beside a street,', 1),
            ('False-color satellite image of Joplin,',
             'False color satellite image of Joplin,', 1),
            ('credits the survivor-interview photograph to NIST.',
             'credits the survivor interview photograph to NIST.', 1),
            ('Figure 2-7 credits NOAA as its radar-image source and NIST for enhancements.',
             'Figure 2-7 credits NOAA as the source of its radar images and NIST for enhancements.', 1),
            ('Current file-history row for the storm photograph,',
             'Current file history row for the storm photograph,', 1),
            ('File-history row for the damage photograph,',
             'File history row for the damage photograph,', 1),
            ('Commons file-history row names this uploader',
             'Commons file history row names this uploader', 1),
            ('Original item credits the image creation to these two people; no biography or exclusive data '
             'ownership inferred.',
             'Original item credits the image creation to these two people. No biography or exclusive data '
             'ownership inferred.', 1),
            ('damaged roof-level construction and debris in the foreground.',
             'damaged roof level construction and debris in the foreground.', 1),
            ('NIST uses this south-side photograph to compare several intact fifth-floor windows with damaged '
             'windows above and below. The report identifies the fifth-floor Behavioral Health Unit windows as '
             'breakage resistant.',
             'NIST uses this photograph of the south side to compare several intact windows on the fifth floor '
             'with damaged windows above and below. The report identifies the windows of the Behavioral Health '
             'Unit on the fifth floor as breakage resistant.', 1),
            ('Seven source-labeled snapshots show',
             'Seven snapshots labeled by the source show', 1),
            ('This helps visitors distinguish storm-scale rotation evidence from direct wind measurements at '
             'damaged buildings.',
             'This helps visitors distinguish evidence of rotation at the scale of the storm from direct wind '
             'measurements at damaged buildings.', 1),
            ('Two foreground people in hard hats and high-visibility clothing work with papers or clipboards.',
             'Two foreground people in hard hats and high visibility clothing work with papers or clipboards.', 1),
            ('a partly open-roof building and hauling equipment appear in the wider scene. Names and '
             'quality-assurance roles belong',
             'hauling equipment and a building with a partly open roof appear in the wider scene. Names and '
             'quality assurance roles belong', 1),
            ('The complete false-color satellite display shows',
             'The complete false color satellite display shows', 1),
            ('The source associates the light-brown track with the May 22 tornado.',
             'The source associates the light brown track with the May 22 tornado.', 1),
            ('shows damaged windows and roof-level structures behind wrecked vehicles,',
             'shows damaged windows and roof level structures behind wrecked vehicles,', 1),
            ('sounding in one three-minute burst and then stopping.',
             'sounding in one burst of three minutes and then stopping.', 1),
            ('primarily to funnel-cloud reports west of Joplin.',
             'primarily to funnel cloud reports west of Joplin.', 1),
            ('The USACE-credited caption describes',
             'The caption credited to USACE describes', 1),
            ('as quality-assurance staff sharing notes on FEMA-assigned debris removal after the Joplin tornado.',
             'as quality assurance staff sharing notes on debris removal assigned by FEMA after the Joplin '
             'tornado.', 1),
            ('a temporary 60-bed field hospital within a week.',
             'a temporary field hospital of 60 beds within a week.', 1),
            ('by the morning of May 29, 2011; component emergency-department readiness by mid-August and full '
             'component operation in early October,',
             'by the morning of May 29, 2011. The article also reports component emergency department '
             'readiness by the middle of August and full component operation in early October,', 1),
            ('The early-2015 permanent hospital remained planned.',
             'The permanent hospital planned for early 2015 remained a plan.', 1),
            ('Mercy reports a 60-bed temporary tent hospital opening on May 28, 2011; a modular hospital replacing '
             'the field hospital in August 2011; and a pre-cast concrete hospital opening in 2012.',
             'Mercy reports a temporary tent hospital of 60 beds opening on May 28, 2011, a modular hospital '
             'replacing the field hospital in August 2011, and a precast concrete hospital opening in 2012.', 1),
            ('to include ICC 500-compliant tornado shelters.',
             'to include tornado shelters that comply with ICC 500.', 1),
            ('to building-safety considerations for selecting',
             'to building safety considerations for selecting', 1),
            ('These attributed whole-track statements remain separate.',
             'These attributed statements about the whole track remain separate.', 1),
            ("It is not a storm-time view or evidence of either person's warning or shelter experience. The "
             'original available still is only 288 by 216 pixels; enlargement cannot recover absent detail.',
             "It is not a view from the time of the storm or evidence of either person's warning or shelter "
             'experience. The original available still is only 288 by 216 pixels. Enlargement cannot recover '
             'absent detail.', 1),
            ('registered optical appearance or street-level wind measurements.',
             'registered optical appearance or wind measurements at street level.', 1),
            ('NIST separately used damage-based inference and a wind model fitted to observed tree falls to '
             'estimate near-surface winds.',
             'NIST separately used both inference from damage and a wind model fitted to observed tree falls '
             'to estimate winds near the surface.', 1),
            ('Atlas does not use that pairing to change its NWS-based chronology.',
             'Atlas does not use that pairing to change its chronology, which is based on the NWS assessment.', 1),
            ('while its structured-data inception field says March 21, 2025.',
             'while the inception field of its structured data says March 21, 2025.', 1),
            ("The public-domain basis is attributed to the file's Commons PD-US-NOAA-NWS notice, not inferred from "
             'any government-hosted image.',
             "The public domain basis is attributed to the file's Commons PD-US-NOAA-NWS notice, not inferred "
             'from any image hosted by the government.', 1),
            ('Motion and first-arrival status are caption claims,',
             'Motion and first arrival status are caption claims,', 1),
            ('Provider display preview, not the source-reported 3376 by 2418 original.',
             'Provider display preview, not the original of 3376 by 2418 that the source reports.', 1),
            ('but the article establishes only an acquisition date; midnight is not adopted as a capture time.',
             'but the article establishes only an acquisition date. Midnight is not adopted as a capture time.', 1),
            ('No whole-video or audio review.',
             'No review of the whole video or of its audio.', 1),
            ('Camera calibration, physical size, continuity, structure-failure order and historical appearance '
             'registration remain unestablished.',
             'Camera calibration, physical size, continuity, historical appearance registration and the order '
             'of structure failures remain unestablished.', 1),
            ('The published resource is not authenticated as a camera-original file.',
             'The published resource is not authenticated as an original camera file.', 2),
            ('The warning-response section uses 54 residents',
             'The warning response section uses 54 residents', 1),
            ('This is an attributed arrival and intended two-site capacity,',
             'This is an attributed arrival and an attributed intended capacity for two sites,', 1),
            ('No cleanup total, property-level condition, completion date or recovery outcome is inferred. '
             'Incidental wind and personnel-total claims in the longer caption are not adopted.',
             'No cleanup total, property level condition, completion date or recovery outcome is inferred. '
             'Incidental claims about wind and personnel totals in the longer caption are not adopted.', 1),
            ('This is an investigation-reported account. Different exposure and damage prevent a controlled '
             'comparison of hospital design or backup-system quality.',
             'This is an account the investigation reports. Different exposure and damage prevent a controlled '
             'comparison of hospital design or backup system quality.', 1),
            ("This extends the existing standing-frame account with the investigation's service-system comparison.",
             "This extends the existing account of the standing frame with the investigation's comparison of "
             'service systems.', 1),
            ('not an exact first-opening clock or proof of full pre-tornado capacity.',
             'not an exact clock for the first opening or proof of capacity fully restored to its level before '
             'the tornado.', 1),
            ('Barbe and Mercy date and component-facility descriptions are presented in separate source-reported '
             'observations with unresolved correspondence.',
             'Barbe and Mercy date and component facility descriptions are presented in separate observations, '
             'each as its source reports it, with unresolved correspondence.', 1),
            ('Provider-related accounts retain distinct facility labels',
             'Accounts related to the provider retain distinct facility labels', 2),
            ('These are NIST-attributed model-code changes. They do not establish local adoption, existing-building '
             'retrofit, compliance or safety of a particular school.',
             'These are model code changes as NIST reports them. They do not establish local adoption, '
             'retrofit of existing buildings, compliance or safety of a particular school.', 1),
            ('This is an agency-reported historical standard change, not certification',
             'This is a historical standard change reported by the agency, not certification', 1),
            ('The county-segment lengths and the roughly six-mile stretch of EF4 and EF5 damage describe other '
             'quantities. They are not summed, averaged or substituted for a whole-track statement.',
             'The county segment lengths and the stretch of roughly six miles of EF4 and EF5 damage describe '
             'other quantities. They are not summed, averaged or substituted for a statement about the whole '
             'track.', 1),
            ('These are reported source-record boundary minutes.',
             'These are boundary minutes as the source records report them.', 1),
            ('a building-impact time or an optical synchronization.',
             'a building impact time or an optical synchronization.', 1),
            ('Retained selected report sections; not a new complete report review.',
             'Retained selected report sections, not a new complete report review.', 1),
            ('This selected-page reading is not a full-report visual review.',
             'This reading of selected pages is not a visual review of the full report.', 1),
            ('Original final-report title page and PDF pages 274 to 277 visually inspected',
             'Original final report title page and PDF pages 274 to 277 visually inspected', 1),
            ('Not a full report or complete hospital-case review.',
             'Not a full report or complete hospital case review.', 1),
            ('Previously inspected PDF page 4 supplies the report-specific rights basis.',
             'Previously inspected PDF page 4 supplies the rights basis specific to the report.', 1),
            ('Not a full report review, original radar-volume analysis or visual footage review.',
             'Not a full report review, original radar volume analysis or visual footage review.', 1),
            ('Selected file-page text inspected October 6, 2026.',
             'Selected text of the file page inspected October 6, 2026.', 2),
            ('No new visual footage, complete technical-report review or source-camera registration.',
             'No new visual footage, complete technical report review or source camera registration.', 1),
            ('are displayed for Download Photo; the gated full-resolution original was not requested.',
             'are displayed for Download Photo. The gated full resolution original was not requested.', 1),
            ('This was selected-page inspection, not the whole report,',
             'This was inspection of selected pages, not the whole report,', 1),
            ('Selected primary web-tool text read October 9, 2026 UTC.',
             'Selected primary text read through a web tool October 9, 2026 UTC.', 1),
            ('Selected primary provider web-tool text read October 9, 2026 UTC.',
             'Selected primary provider text read through a web tool October 9, 2026 UTC.', 1),
            ('Ordinary watch-page access and exact playable metadata inspected October 12, 2026.',
             'Ordinary watch page access and exact playable metadata inspected October 12, 2026.', 1),
            ('Further seeks timed out; no challenge or access control was bypassed.',
             'Further seeks timed out. No challenge or access control was bypassed.', 1),
            ('No full StoryMap photographic review or camera-original authentication is claimed.',
             'No full StoryMap photographic review or camera original authentication is claimed.', 1),
            ('Legacy event-detail URLs redirected',
             'Legacy event detail URLs redirected', 1),
            ('have no other source or copyright-holder credit.',
             'have no other source or copyright holder credit.', 1),
            ('displays no separately credited third-party copyright holder. Hosting this selected complete '
             "report-figure derivative uses NOAA's content guidance",
             'displays no separately credited third party copyright holder. Hosting this selected complete '
             "derivative of a report figure uses NOAA's content guidance", 1),
            ('and the report-specific US Government publication statement on PDF page 4.',
             'and, on PDF page 4, the US Government publication statement specific to the report.', 1),
            ('source and license links, and unchanged-image statement. Any adaptation would require applicable '
             'share-alike terms.',
             'source and license links, and the statement that the image is unchanged. Any adaptation would '
             'require applicable share alike terms.', 1),
            ('That is the item-specific attributed reuse basis, not a blanket government-domain rule.',
             'That is the attributed reuse basis specific to the item, not a blanket government domain rule.', 1),
            ('Commons cautions that third-party NOAA/NWS material',
             'Commons cautions that third party NOAA/NWS material', 1),
            ('Commons separately asserts official-duty USACE public-domain work,',
             'Commons separately asserts public domain USACE work done as an official duty,', 1),
            ('Item-specific PUBLIC DOMAIN assertion with DVIDS policy',
             'PUBLIC DOMAIN assertion specific to the item, with DVIDS policy', 1),
            ('The policy retains privacy/publicity, third-party IP and mark restrictions. No '
             'employment/official-duty proof or separate portrayed-person permissions were independently obtained.',
             'The policy retains privacy/publicity, third party IP and mark restrictions. No proof of '
             'employment/official duty and no separate permissions from the people portrayed were '
             'independently obtained.', 1),
            ('separately reserves identified third-party copyright.',
             'separately reserves identified third party copyright.', 1),
            ('This decision covers this attributed educational display only; it is not a blanket public-domain '
             'declaration for ASTER data.',
             'This decision covers this attributed educational display only. It is not a blanket public domain '
             'declaration for ASTER data.', 1),
            ('Source-linked paraphrases only.',
             'Only paraphrases with source links.', 1),
            ('Credited GeoEye/Pictometry imagery and third-party photographs remain unhosted.',
             'Credited GeoEye/Pictometry imagery and third party photographs remain unhosted.', 1),
            ('Source-linked paraphrase only,',
             'Only a paraphrase with source links,', 1),
            ('Source-linked attributed paraphrase only,',
             'Only an attributed paraphrase with source links,', 1),
            ('Copyright remains with its owners; this is not a republishing license.',
             'Copyright remains with its owners. This is not a republishing license.', 1),
            ('Agency metadata declares NOAA-produced data public domain in the United States',
             'Agency metadata declares data produced by NOAA to be public domain in the United States', 1),
            ('This is the agency-declared reuse basis for these two resources,',
             'The reuse basis for these two resources is the one the agency declares,', 1),
            ('Attributed metadata, paraphrase and original publisher links only; no new media is hosted.',
             'Attributed metadata, paraphrase and original publisher links only. No new media is hosted.', 1),
            ('Section 2, printed pages 2658 to 2659; Figure 4 panels a to c, page 2664; Figure 9 panels a to c, '
             'page 2672; Figure 11 panels a to c, page 2677.',
             'Section 2, printed pages 2658 to 2659. Figure 4 panels a to c, page 2664. Figure 9 panels a to '
             'c, page 2672. Figure 11 panels a to c, page 2677.', 0),
            ('This navigation comparison uses the existing NWS-based chronology.',
             'This navigation comparison uses the existing chronology, which is based on the NWS assessment.', 0),
            ('from the Section 2 limited case study; they do not share a population denominator.',
             'from the Section 2 limited case study, and they do not share a population denominator.', 0),
        ),
    }, {
        'previous_file': 'archive/joplin-2011-c580b983243cd30eee54.json',
        'previous_wire': 'a8cabeec87bd10cb2e5bfb1106827c040b0faf5b7c3a3e505aa0bd1ef1055a88',
        'previous': 'c580b983243cd30eee54e1164aa393d29aca6d0b33d88e60140273779b16d8a1',
        'current_file': 'archive/joplin-2011-a491da0b1786231ed42c.json',
        'current_wire': 'f3c3f21c53944cc194779dd15f9221c63828223a5c00a3a0d1097b298570f954',
        'current': 'a491da0b1786231ed42c0e5dae1d31da7e8c251500c46567e64dbd2681d84592',
        'previous_history_file': 'archive/joplin-2011-history-6609f94a7514863a90a2.json',
        'previous_history_wire': 'cf57523e6b8429e63ef2dbaec4d1b49bb6c6c91e3b8e48cf25932d0d1b21ec8c',
        'history_file': 'archive/joplin-2011-history-0abd55010f3000ce59c6.json',
        'history_wire': '2c0c97b8f8598f0c980de48e9d2bb47bb93139147635d51682b38a94974504bf',
        'previous_index_sha256': 'fa9a97681f241c89c9000b1ba54c27d018b7f9ca690ad728a8c748c1a32f3fbc',
        'current_index_sha256': 'a41e5b9a103ecaba1746dc735ab41b686a605b6d43793f9af0477318309d3abd',
        'candidate_sha256': '84e1f5fd196c24dbaed73605e7f21820fbd4892da2804ecbf8ce8a5b55513f82',
        # No sentence of the dossier changes, and the edge names no phrase.
        'strings': 0,
        'recasts': (),
        # The dossier listed the whole configuration file and lists its own entry of it from here on.
        # The row gives the file, the digest the dossier listed, the entry and its digest.
        'input_parts': (
            ('research/archive-dossiers.json',
             '72dd3cbb7a0ec97e81fe1ba74bab92259d4e33d7eb41ed3bf9bcab0de2d441f0',
             'research/archive-dossiers.json#joplin-2011',
             '6973c55dc8e61cf48cab48911c241c6333309061319609a3c6f26b83f8213be0'),
        ),
    }, {
        'previous_file': 'archive/joplin-2011-a491da0b1786231ed42c.json',
        'previous_wire': 'f3c3f21c53944cc194779dd15f9221c63828223a5c00a3a0d1097b298570f954',
        'previous': 'a491da0b1786231ed42c0e5dae1d31da7e8c251500c46567e64dbd2681d84592',
        'current_file': 'archive/joplin-2011-14ed0ee9ce58cc2cd7be.json',
        'current_wire': '226e6ce86cf67f0c3eeb6b4d656cb660fbf062ced9323fb7329259dd49031b47',
        'current': '14ed0ee9ce58cc2cd7bee47c42655407159ea67e463e43097d2da3ca41dbdfff',
        'previous_history_file': 'archive/joplin-2011-history-0abd55010f3000ce59c6.json',
        'previous_history_wire': '2c0c97b8f8598f0c980de48e9d2bb47bb93139147635d51682b38a94974504bf',
        'history_file': 'archive/joplin-2011-history-88c5ec6d96f8011d8ffe.json',
        'history_wire': '0b1ff014e455d0a87a556f826d0637805e37228f70583b886751373e48e4ce87',
        'previous_index_sha256': 'a41e5b9a103ecaba1746dc735ab41b686a605b6d43793f9af0477318309d3abd',
        'current_index_sha256': '0ce06a05b33dafc7f3a5236928ce3eff691ba137d5add38ce5c1710c1bcd876e',
        'candidate_sha256': 'b8934766bcf374d623a97ffdd2d3a09571e72a8d6c0cd3b5dc3953ffaf42050d',
        'strings': 1,
        'names': ('Joplin', 'Jasper County', 'Central City', 'NCEI'),
        # The notes that say why a source record belongs to the event. The catalogue repeats them.
        'recasts': (
            ('through Jasper County; source title uses the starting locality Central City.',
             'through Jasper County. The source title uses the starting locality Central City.', 1),
        ),
    }, {
        'previous_file': 'archive/joplin-2011-14ed0ee9ce58cc2cd7be.json',
        'previous_wire': '226e6ce86cf67f0c3eeb6b4d656cb660fbf062ced9323fb7329259dd49031b47',
        'previous': '14ed0ee9ce58cc2cd7bee47c42655407159ea67e463e43097d2da3ca41dbdfff',
        'current_file': 'archive/joplin-2011-4f44a1575d1e6da818aa.json',
        'current_wire': 'a712ae59e57779cb6c0fce7d15f7640850de0bd104736bb1249d8d22dc17a0ab',
        'current': '4f44a1575d1e6da818aa1e3b0e4a9bd5ca9eb1f28d78aee7a740e55d86e80371',
        'previous_history_file': 'archive/joplin-2011-history-88c5ec6d96f8011d8ffe.json',
        'previous_history_wire': '0b1ff014e455d0a87a556f826d0637805e37228f70583b886751373e48e4ce87',
        'history_file': 'archive/joplin-2011-history-952b26e12513c5c8053d.json',
        'history_wire': '189bd8792a7d6332500bf6e2a39d356f8a31d2e77b03b80e4c52055811d25848',
        'previous_index_sha256': '0ce06a05b33dafc7f3a5236928ce3eff691ba137d5add38ce5c1710c1bcd876e',
        'current_index_sha256': '7587460ce720079d36fc9a9aed99d2e3b5abbcad6fd05cb8f6cb0175a8e778b9',
        'candidate_sha256': 'ef69abf3e6ccd3ee79f767bbc8c3c52596f622171a209c9f4144685567e0b2f1',
        'strings': 0,
        'names': ('Joplin', 'Atlas', 'UTC'),
        # Each note stood after a reported value and now stands in the basis note beside it: the place or
        # clock, the value that stays, the note it loses, the basis note before, the sentence it gains
        # and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'time', 'event'),
             'May 22, 2011 tornado, associated by the source caption',
             '; this photograph describes later recovery.',
             None,
             'This photograph describes later recovery.', 1),
            (('observations', '*', 'time', 'event'),
             'May 29, 2011 setup bound; mid-August and early October with contextual year 2011; April 15 with '
             'inferred year 2012.',
             ' Separate reported phases, no UTC alignment.',
             None,
             'The dates belong to separate reported phases, with no UTC alignment.', 1),
            (('observations', '*', 'time', 'event'),
             'May 28, 2011; August 2011 with month precision; 2012 with year precision.',
             ' Provider-reported opening descriptions, no UTC alignment.',
             None,
             'The dates come from opening descriptions reported by the provider, with no UTC alignment.', 1),
            (('media', '*', 'time', 'event'),
             'May 22, 2011 tornado, associated by the source caption',
             '; this photograph describes later recovery.',
             None,
             'This photograph describes later recovery.', 1),
            (('media', '*', 'place'),
             'Source-associated with Joplin, Missouri.',
             ' Satellite raster is unregistered in Atlas; no coordinates or camera viewpoint assigned.',
             'Primary source association only. No registration or measurement from visual resemblance.',
             'The satellite raster is unregistered in Atlas, and no coordinates or camera viewpoint are assigned.', 1),
        ),
        'recasts': (),
    }, {
        'previous_file': 'archive/joplin-2011-4f44a1575d1e6da818aa.json',
        'previous_wire': 'a712ae59e57779cb6c0fce7d15f7640850de0bd104736bb1249d8d22dc17a0ab',
        'previous': '4f44a1575d1e6da818aa1e3b0e4a9bd5ca9eb1f28d78aee7a740e55d86e80371',
        'current_file': 'archive/joplin-2011-fbf42614fdb64d356c24.json',
        'current_wire': '19ffad62ceaa8e5a68533b447014775b8ba6d8735860dcc0df286603b09ddf8b',
        'current': 'fbf42614fdb64d356c2415f33b91bcddcbabe2c70ccbd6b58089dc0a26a722bc',
        'previous_history_file': 'archive/joplin-2011-history-952b26e12513c5c8053d.json',
        'previous_history_wire': '189bd8792a7d6332500bf6e2a39d356f8a31d2e77b03b80e4c52055811d25848',
        'history_file': 'archive/joplin-2011-history-96f2bcb35712f7b2a3a2.json',
        'history_wire': '7aeaf6560184c3abc46a89754965e0e23d0c1a960d85bbffc72ebe8ae48ba2c5',
        'previous_index_sha256': '7587460ce720079d36fc9a9aed99d2e3b5abbcad6fd05cb8f6cb0175a8e778b9',
        'current_index_sha256': '66f607954be387d6422a6de03565cba431a7fcba20df7386002773a98d178a9a',
        'candidate_sha256': '8f43f596a162e5a834922af30a43a9cd23ea100374708d202a4d82c034e96c27',
        # No sentence of the dossier changes, and the edge names no phrase.
        'strings': 0,
        'recasts': (),
        # The chronology of the warning replay changed with this version, and the dossier lists it as an
        # input. The row gives the file, the digest the dossier listed and the digest it lists now.
        'seed_files': (
            ('exhibits/joplin-2011/chronology.json',
             '7831098e6022d9bb24a763c654925d1d06d5adfc1205adf6f3d0302bf9a0968a',
             '4f077ee754e3fe81bb0959f9d51bcbfe32c807505688b9045270dc4fc64f1d4e'),
        ),
        # The file changed by the retained version it names and by nothing else: the name of the version
        # file, the digest of the dossier and the digest of the file, each in the radar context and in the
        # reading context. Each row gives the file, the value before, the value now and its count.
        'seed_values': (
            ('exhibits/joplin-2011/chronology.json',
             'archive/joplin-2011-7c592efa31cda80b84ce.json',
             'archive/joplin-2011-4f44a1575d1e6da818aa.json', 2),
            ('exhibits/joplin-2011/chronology.json',
             '7c592efa31cda80b84ceef2928fa1582b91428f1d0c05e024fa70f6c24e35d68',
             '4f44a1575d1e6da818aa1e3b0e4a9bd5ca9eb1f28d78aee7a740e55d86e80371', 2),
            ('exhibits/joplin-2011/chronology.json',
             '3852134271d99837893f69987a70712901c71fa29e3c874df424c78c9d5a08cd',
             'a712ae59e57779cb6c0fce7d15f7640850de0bd104736bb1249d8d22dc17a0ab', 2),
        ),
    }, {
        'previous_file': 'archive/joplin-2011-fbf42614fdb64d356c24.json',
        'previous_wire': '19ffad62ceaa8e5a68533b447014775b8ba6d8735860dcc0df286603b09ddf8b',
        'previous': 'fbf42614fdb64d356c2415f33b91bcddcbabe2c70ccbd6b58089dc0a26a722bc',
        'current_file': 'archive/joplin-2011-09d52d18a513473b5853.json',
        'current_wire': 'c42f606973f689d777e297342ba1866e3a4f67a5a920359b455d0ce963fa3c22',
        'current': '09d52d18a513473b58530644e2b9741399978bc2a40f40a19499875cc95e2582',
        'previous_history_file': 'archive/joplin-2011-history-96f2bcb35712f7b2a3a2.json',
        'previous_history_wire': '7aeaf6560184c3abc46a89754965e0e23d0c1a960d85bbffc72ebe8ae48ba2c5',
        'history_file': 'archive/joplin-2011-history-2d3a75959226c97c573a.json',
        'history_wire': '0e397b28c110a35d745eefc670d4948858f23fe6dac69289d8af55af22161c5d',
        'previous_index_sha256': '66f607954be387d6422a6de03565cba431a7fcba20df7386002773a98d178a9a',
        'current_index_sha256': '1f83a423453fa25a518a0fdd1617243898a21bd2c73e7345d23ecb49b429f622',
        'candidate_sha256': '393f1de30832fc2556a5b18553af7d2130d7d5f539dd886504ad0576d0b25435',
        'strings': 31,
        'names': ('UTC', 'Flickr', 'Atlas'),
        # Review notes and notes on what was not reviewed.
        'prose_paths': (
            ('observations', '*', 'review'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'unreviewed'),
        ),
        # Two basis notes under an event time and one under a place.
        'held_notes': (
            ('observations', '*', 'time', 'event', 'basis'),
            ('media', '*', 'place', 'basis'),
        ),
        # The chronology of the warning replay holds three of the phrases. The last two of them stand in
        # no string of the dossier.
        'seed_files': (
            ('exhibits/joplin-2011/chronology.json',
             '4f077ee754e3fe81bb0959f9d51bcbfe32c807505688b9045270dc4fc64f1d4e',
             'fc9d40f92e32e149cd9ef747fc96d2ddc5a2117401f42cd1c7847e563a766fe7'),
        ),
        # Each row gives the place or clock, the value that stays, the note it loses, the basis note before,
        # the sentence that note gains and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'place'),
             'Joplin, Missouri.',
             ' Historical siren policy described in the July 2011 assessment.',
             'Historical policy and interview scope only. No individual, camera or event location is registered.',
             'The July 2011 assessment describes the siren policy of Joplin at that time.', 1),
            (('observations', '*', 'place'),
             'Joplin, Missouri.',
             ' Historical warning context only.',
             'Named historical warning context only. No individual alert receiver, camera or event location is '
             'registered.',
             'The assessment describes the siren activations in the city and the tornado warnings issued for parts '
             'of Jasper County.', 1),
            (('observations', '*', 'time', 'event'),
             'May 22 and by May 23, 2011, as reported by NIST.',
             ' No hourly or UTC alignment.',
             None,
             'The report gives the two days. No alignment to an hour or to UTC is made.', 1),
            (('observations', '*', 'time', 'event'),
             'Following the May 22, 2011 tornado.',
             ' Individual failures have no registered impact time.',
             None,
             'The report attributes the damage to the tornado. No time is established for any individual failure.', 1),
            (('observations', '*', 'time', 'event'),
             'May 22 through May 31, 2011.',
             ' Table date and time strings remain source labels without a supplied timezone.',
             None,
             'The table gives a date for each entry and an hour for all but the first, which reads late afternoon. '
             'These remain labels of the source, which supplies no time zone.', 1),
            (('observations', '*', 'time', 'event'),
             'Within a week after May 22, 2011, as reported by NIST.',
             ' No exact first-opening date or UTC alignment.',
             None,
             'The report says that the field hospital was set up within a week. No exact opening date or UTC '
             'alignment is established.', 1),
            (('observations', '*', 'time', 'event'),
             'July 23, 2011 at 8:39 a.m., attributed arrival caption.',
             ' Timezone and clock accuracy unverified.',
             None,
             'The caption gives the day and the time, and the date field of the page gives the year. The time zone '
             'and the accuracy of the clock are unverified.', 1),
            (('observations', '*', 'time', 'capture'),
             'July 23, 2011 at 10:24:01, original camera metadata with subseconds 10.',
             ' Clock and timezone unverified.',
             None,
             'The metadata of the photograph gives the time. The clock and its time zone are unverified.', 1),
            (('observations', '*', 'time', 'publication'),
             'September 4, 2018 at 17:57, Commons upload display label.',
             ' Original Flickr publication not independently inspected.',
             None,
             'The page shows this time for the upload. The original publication on Flickr was not independently '
             'inspected.', 1),
            (('media', '*', 'time', 'event'),
             'July 23, 2011 at 8:39 a.m., attributed arrival caption.',
             ' Timezone and clock accuracy unverified.',
             None,
             'The caption gives the day and the time, and the date field of the page gives the year. The time zone '
             'and the accuracy of the clock are unverified.', 1),
            (('media', '*', 'time', 'capture'),
             'July 23, 2011 at 10:24:01, original camera metadata with subseconds 10.',
             ' Clock and timezone unverified.',
             None,
             'The metadata of the photograph gives the time. The clock and its time zone are unverified.', 1),
            (('media', '*', 'time', 'publication'),
             'September 4, 2018 at 17:57, Commons upload display label.',
             ' Original Flickr publication not independently inspected.',
             None,
             'The page shows this time for the upload. The original publication on Flickr was not independently '
             'inspected.', 1),
            (('observations', '*', 'time', 'event'),
             'May 22, 2011 tornado',
             ', associated by the source caption',
             'This photograph describes later recovery.',
             'It is associated with the tornado by the source caption, and the date field of the page gives the '
             'year.', 1),
            (('observations', '*', 'time', 'capture'),
             'July 4, 2011, labeled Date Taken by DVIDS.',
             ' Capture time-of-day and timezone unestablished.',
             None,
             'The page gives the date alone. The time of day and the time zone of the capture are unestablished.', 1),
            (('observations', '*', 'time', 'publication'),
             'July 4, 2011 at 19:47, labeled Date Posted by DVIDS.',
             ' Posting timezone unestablished and separate from capture.',
             None,
             'The page gives the date and the time of the posting, which is separate from the capture. The time '
             'zone is unestablished.', 1),
            (('media', '*', 'time', 'event'),
             'May 22, 2011 tornado',
             ', associated by the source caption',
             'This photograph describes later recovery.',
             'It is associated with the tornado by the source caption, and the date field of the page gives the '
             'year.', 1),
            (('media', '*', 'time', 'capture'),
             'July 4, 2011, labeled Date Taken by DVIDS.',
             ' Capture time-of-day and timezone unestablished.',
             None,
             'The page gives the date alone. The time of day and the time zone of the capture are unestablished.', 1),
            (('media', '*', 'time', 'publication'),
             'July 4, 2011 at 19:47, labeled Date Posted by DVIDS.',
             ' Posting timezone unestablished and separate from capture.',
             None,
             'The page gives the date and the time of the posting, which is separate from the capture. The time '
             'zone is unestablished.', 1),
        ),
        'recasts': (
            ('No new visual footage, complete technical report review or source camera registration.',
             'No new visual footage, complete technical report review or established position of the source '
             'camera.', 1),
            ('or independent geographic registration acquired.',
             'or independent map alignment acquired.', 1),
            ('No polygon geometry is registered in this player.',
             'No polygon geometry is drawn in this player.', 1),
            ('or response clock registration is claimed.',
             'or individual response time is claimed.', 1),
            ('or alert clock registration is claimed.',
             'or individual reception time is claimed.', 1),
            ('No occupancy, camera registration or synchronized clock is claimed.',
             'No occupancy, camera position or synchronized clock is claimed.', 2),
            ('No new storm clock or geography is registered.',
             'No new storm clock or geography is established.', 2),
            ('Exact capture time and camera location are unregistered.',
             'Exact capture time and camera location have not been established.', 1),
            ('No human review or new historical registration is claimed.',
             'No human review, newly established historical time or camera position is claimed.', 2),
            ('Exact camera time and position are unregistered.',
             'Exact camera time and position have not been established.', 1),
            ('Camera time, position and calibration remain unregistered.',
             'Camera time, position and calibration have not been established.', 1),
            ('No review of the full report and no new historical registration is claimed.',
             'No review of the full report and no newly established historical time or camera position is '
             'claimed.', 1),
            ('raw radar volumes, registered optical appearance or wind measurements at street level.',
             'raw radar volumes, a camera view with a known time and position, or wind measurements at street '
             'level.', 1),
            ('Exact camera location and capture time remain unregistered.',
             'Exact camera location and capture time have not been established.', 1),
            ('reuse and unregistered camera/clock are recorded separately.',
             'reuse and the unestablished time and position of the camera are recorded separately.', 2),
            ('No human footage review or registration is claimed.',
             'No human footage review, established time or camera position is claimed.', 2),
            ('The depicted location has not been registered.',
             'The depicted location has not been established.', 1),
            ('wind value, camera registration or individual outcome is established.',
             'wind value, camera position or individual outcome is established.', 1),
            ('Camera position and viewing geometry remain unregistered.',
             'Camera position and viewing geometry have not been established.', 2),
            ('No human or registered reconstruction review is claimed.',
             'No human review and no review of a reconstruction is claimed.', 2),
            ('The dates belong to separate reported phases, with no UTC alignment.',
             'The article prints the year with the date in May and leaves it out with the later ones. The dates '
             'belong to separate phases the article reports, with no UTC alignment.', 1),
            ('The dates come from opening descriptions reported by the provider, with no UTC alignment.',
             'The page of the provider lists these three openings under these dates. No UTC alignment is made.', 1),
            ('No registration or measurement from visual resemblance. The satellite raster is unregistered in '
             'Atlas,',
             'No measurement is taken from visual resemblance. The satellite raster is not aligned to a map in '
             'Atlas,', 1),
            ('They are not observations registered to this clock.',
             'They are not observations tied to this clock.', 0),
            ('Their individual reception and response times remain unregistered.',
             'Their individual reception and response times have not been established.', 0),
            ('continuity, historical appearance registration and the order of structure failures remain '
             'unestablished.',
             'continuity, the historical time and camera position, and the order of structure failures remain '
             'unestablished.', 1),
            ('original camera files and historical registration.',
             'original camera files, and the historical time and camera position.', 1),
            ('No interval of historically registered visual appearance is published.',
             'No interval of visual appearance tied to a known time and camera position is published.', 1),
        ),
    }, {
        'previous_file': 'archive/joplin-2011-09d52d18a513473b5853.json',
        'previous_wire': 'c42f606973f689d777e297342ba1866e3a4f67a5a920359b455d0ce963fa3c22',
        'previous': '09d52d18a513473b58530644e2b9741399978bc2a40f40a19499875cc95e2582',
        'current_file': 'archive/joplin-2011-0235c4a2cca860cc04b1.json',
        'current_wire': 'c069db829ba8e3039c1b68ae6be5534c6723f25e27421dec1ac9e8f6e0f9b94e',
        'current': '0235c4a2cca860cc04b11091423d9de25a6fa489eecb34707eeb728312b7496f',
        'previous_history_file': 'archive/joplin-2011-history-2d3a75959226c97c573a.json',
        'previous_history_wire': '0e397b28c110a35d745eefc670d4948858f23fe6dac69289d8af55af22161c5d',
        'history_file': 'archive/joplin-2011-history-9f8ee779bc8e73432397.json',
        'history_wire': '87776ba752d414754e5ce5f106c277ec23a1650d7a928b971209bafb346170a7',
        'previous_index_sha256': '1f83a423453fa25a518a0fdd1617243898a21bd2c73e7345d23ecb49b429f622',
        'current_index_sha256': 'd81cb5b30876329b09a275d95cfc3a0279eb1592e8d7e5df01f3bceafbedc0e9',
        'candidate_sha256': 'dad165f345008f62f55c70404ede41d1dd01c60532b4acf26e8aeb751ce63b96',
        # No sentence of the dossier changes, and the edge names no phrase.
        'strings': 0,
        'recasts': (),
        # The chronology of the warning replay changed with this version, and the dossier lists it as an
        # input. The row gives the file, the digest the dossier listed and the digest it lists now.
        'seed_files': (
            ('exhibits/joplin-2011/chronology.json',
             'fc9d40f92e32e149cd9ef747fc96d2ddc5a2117401f42cd1c7847e563a766fe7',
             '3cbf9e15b7b3c8e885e7b038363302c1569454d92d18c2951063c49b908aae9e'),
        ),
        # The file changed by the retained version it names and by nothing else: the name of the version
        # file, the digest of the dossier and the digest of the file, each in the radar context and in the
        # reading context. Each row gives the file, the value before, the value now and its count.
        'seed_values': (
            ('exhibits/joplin-2011/chronology.json',
             'archive/joplin-2011-4f44a1575d1e6da818aa.json',
             'archive/joplin-2011-09d52d18a513473b5853.json', 2),
            ('exhibits/joplin-2011/chronology.json',
             '4f44a1575d1e6da818aa1e3b0e4a9bd5ca9eb1f28d78aee7a740e55d86e80371',
             '09d52d18a513473b58530644e2b9741399978bc2a40f40a19499875cc95e2582', 2),
            ('exhibits/joplin-2011/chronology.json',
             'a712ae59e57779cb6c0fce7d15f7640850de0bd104736bb1249d8d22dc17a0ab',
             'c42f606973f689d777e297342ba1866e3a4f67a5a920359b455d0ce963fa3c22', 2),
        ),
    }),
    'moore-2013': ({
        'previous_file': 'archive/moore-2013-2c71bdb17f121b0c00af.json',
        'previous_wire': '7ba85ca684ea557d3c9c2d2899c520ad8dfad7e3cdcf6c30711047ede4ea2a80',
        'previous': '2c71bdb17f121b0c00afb869aa7cc6482e1aad99fd51df238d2abbd92b24e167',
        'current_file': 'archive/moore-2013-b598d0208963b633a6b4.json',
        'current_wire': '16df878f27f67ff65065c30c1608387060b6048fcf0c9c52763d622bf498c858',
        'current': 'b598d0208963b633a6b43af8f42209c67b96dda02760203b949d4abbc0423d85',
        'previous_history_file': 'archive/moore-2013-history-454e9d78f7850080b801.json',
        'previous_history_wire': '0d265b232014cc7e5ede85e72f3ee12de3d6c6c70b685dd60d1ce3eb7edeb346',
        'history_file': 'archive/moore-2013-history-f0e287d3dda352c1c14b.json',
        'history_wire': '1960d2bafd0f255e315e33a801fdb9bb332f412d0362a95e9920022660d928c6',
        'previous_index_sha256': '4e616102f22d1b4664d3180b7a7b6d49f7ce2a83c726e889e95adb68195bb4fd',
        'current_index_sha256': '840a1cf5e93b83edba638fee9bf6120cf847c451c16731e3e79925cfa70b6982',
        'candidate_sha256': '73ee6b0c384196e95f81016f71e1ddbbbf2df60b8d0edf0f9e02e50d62d5834c',
        'strings': 69,
        # The first recast of this dossier. It follows the citation edge that added the paper of Atkins and
        # colleagues. Every name in reader prose keeps its count.
        'names': (
            'Moore', 'Newcastle', 'Norman', 'NWS', 'NOAA', 'NIST', 'NCEI', 'IEM', 'VTEC', 'PDF', 'CSV', 'SHA256',
            'Briarwood', 'Plaza', 'EF0', 'EF4', 'EF5', 'CDT', 'UTC', 'Doug Speheger', 'Bruce Thoren',
            'Warren Theater', 'Decision Support', 'Storm Data', 'Damage Photos', 'Western Avenue', 'TOROUN',
            'Cleveland', 'SP 1164', 'c20260323', 'bruce_command.jpg', '#idss',
        ),
        # The locators, reviews, revisions, titles and the summary the recast also reaches.
        'prose_paths': (
            ('summary',),
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('sources', '*', 'title'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('observations', '*', 'title'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
        ),
        # One place basis, three bases of a capture time and two alt texts.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('observations', '*', 'time', 'capture', 'basis'),
            ('media', '*', 'time', 'capture', 'basis'),
            ('media', '*', 'transformation', 'alt'),
        ),
        # Every replaced phrase, its replacement and how often it stands in the dossier.
        'recasts': (
            ('with a source-backed account of its path',
             'with a sourced account of its path', 1),
            ('Creator attribution for contributed photographs remains item-specific.',
             'Creator attribution for contributed photographs remains specific to each item.', 1),
            ('This is item-group source attribution, not a camera calibration.',
             'This is a source attribution for the group of items, not a camera calibration.', 1),
            ('NWS Norman is their issuer; the archive is not their original author.',
             'NWS Norman is their issuer. The archive is not their original author.', 1),
            ('command-post caption',
             'command post caption', 3),
            ('Third-party tornado photographs',
             'Third party tornado photographs', 2),
            ('local time; underlying incident and radio logs were not inspected.',
             'local time. Underlying incident and radio logs were not inspected.', 1),
            ('Preliminary labels and older interpretations persist; not a recovered 2013 page edition.',
             'Preliminary labels and older interpretations persist. This is not a recovered 2013 page edition.', 1),
            ('use the NWS government-material policy after exact item review.',
             'use the NWS policy on government material after exact item review.', 1),
            ('other third-party contributions do not inherit that basis.',
             'other third party contributions do not inherit that basis.', 1),
            ('the Briarwood EF5-to-EF4 revision and county injury allocation.',
             'the Briarwood revision from EF5 to EF4 and the county injury allocation.', 1),
            ('redirected to a text-empty access app in the available web tool',
             'redirected to an access app that showed no text in the available web tool', 1),
            ('and source-object SHA256 as event 451537.',
             'and source object SHA256 as event 451537.', 1),
            ('The specific date of the school-rating correction is not established.',
             'The specific date of the correction to the school rating is not established.', 1),
            ('Original 40-page PDF opened; relevant May 20 county entries',
             'Original PDF (40 pages) opened. Relevant May 20 county entries', 1),
            ('communication and partner-briefing sections.',
             'communication and partner briefing sections.', 1),
            ('Original 63-page PDF text opened and selected relevant sections read.',
             'Text of the original PDF (63 pages) opened and selected relevant sections read.', 1),
            ('Aggregate performance metrics are not Moore-only measurements.',
             'Aggregate performance metrics are not measurements of Moore alone.', 1),
            ('Scope; printed page 22 / PDF 46 and footnote 30 on siren clocks; chapter 4 on the two schools and '
             'medical center, especially printed pages 44 to 49 / PDF 68 to 73; copyright notice.',
             'Scope. Printed page 22 / PDF 46 and footnote 30 on siren clocks. Chapter 4 on the two schools '
             'and medical center, especially printed pages 44 to 49 / PDF 68 to 73. Copyright notice.', 1),
            ('PDF pages 53 and 55; section 4.3,',
             'PDF pages 53 and 55, and section 4.3,', 1),
            ('Original 84-page PDF text and NIST publication metadata opened.',
             'Text of the original PDF (84 pages) and the NIST publication metadata opened.', 1),
            ('complete figure-pixel review is claimed.',
             'complete review of figure pixels is claimed.', 1),
            ('TOROUN; VTEC',
             'TOROUN. VTEC', 2),
            ('CDT; stated expiry',
             'CDT. Stated expiry', 2),
            ('tornado-emergency warning',
             'tornado emergency warning', 2),
            ('Use of NOAA/NWS Data and Products; separately licensed third-party mapping and imagery.',
             'Use of NOAA/NWS Data and Products. Separately licensed third party mapping and imagery.', 1),
            ('agency/third-party policy were read.',
             'the policy on agency and third party material were read.', 1),
            ('exact capture clock are unknown; the caption supplies the May 22 day.',
             'exact capture clock are unknown. The caption supplies the May 22 day.', 1),
            ('under the NWS agency-material use policy at https://www.weather.gov/disclaimer.',
             'under the NWS policy at https://www.weather.gov/disclaimer for using agency material.', 1),
            ('Preserve full frame, source and credit; no NOAA/NWS endorsement.',
             'Preserve full frame, source and credit. No NOAA/NWS endorsement.', 1),
            ('or other third-party items.',
             'or other third party items.', 1),
            ('Whole-track and county dimensions describe different scopes',
             'Dimensions for the whole track and for each county describe different scopes', 1),
            ('events 451537 and 451572; NWS whole-track summary.',
             'events 451537 and 451572. NWS summary of the whole track.', 1),
            ('a roughly 14-mile whole track with maximum EF5 damage.',
             'a whole track of roughly 14 miles with maximum EF5 damage.', 1),
            ('The allocation is source-reported and estimated.',
             'The allocation is reported by the source and estimated.', 1),
            ('Repeated whole-track totals in narratives are not additional casualties.',
             'Totals for the whole track repeated in narratives are not additional casualties.', 1),
            ('CDT; VTEC validity 20:01–20:45 UTC.',
             'CDT. VTEC validity 20:01 to 20:45 UTC.', 1),
            ('A precise-looking siren label is not a calibrated delay',
             'A siren label that looks precise is not a calibrated delay', 1),
            ('a first siren-computer reading of 2:42:34 p.m.',
             'a first reading of 2:42:34 p.m. from the siren computer', 1),
            ('does not measure a 2-minute 34-second activation delay.',
             'does not measure an activation delay of 2 minutes 34 seconds.', 1),
            ('the Western Avenue crossing; compare NWS hub',
             'the Western Avenue crossing. Compare with the NWS hub', 1),
            ('the whole-track maximum',
             'the maximum for the whole track', 2),
            ('A limited post-event reconnaissance is not a controlled comparison',
             'A limited reconnaissance after the event is not a controlled comparison', 1),
            ('emergency operations and facility-performance observations.',
             'emergency operations and facility performance observations.', 1),
            ('did not preserve functionality; the facility was subsequently demolished.',
             'did not preserve functionality. The facility was subsequently demolished.', 1),
            ('attributes the damage-photo group to NWS meteorologist Doug Speheger during the Moore-area survey on',
             'attributes the group of damage photos to NWS meteorologist Doug Speheger during the survey of '
             'the Moore area on', 1),
            ('NWS Damage Photos introduction; no hour or zone supplied.',
             'NWS Damage Photos introduction, with no hour or zone supplied.', 1),
            ('May 20 preceding wind entries; compare NIST SP 1164',
             'May 20 preceding wind entries. Compare with NIST SP 1164', 1),
            ('an earlier short-lived EF0 tornado.',
             'a brief earlier EF0 tornado.', 1),
            ('No deciding new revision-history study is claimed.',
             'No deciding new study of the revision history is claimed.', 1),
            ('Selected original NIST PDF text re-read October 19, 2026 UTC.',
             'Selected original NIST PDF text read again on October 19, 2026 UTC.', 3),
            ('Printed-page and PDF-page locators checked against the original text.',
             'Locators for printed pages and PDF pages checked against the original text.', 3),
            ('proposed explanations remain source-attributed.',
             'proposed explanations remain attributed to the source.', 3),
            ('NIST documents roof-system loss and perimeter-wall collapse',
             'NIST documents roof system loss and perimeter wall collapse', 1),
            ('NIST suggests steel-frame redundancy',
             'NIST suggests steel frame redundancy', 1),
            ('footnotes 43 to 48; printed page 38',
             'footnotes 43 to 48. Printed page 38', 1),
            ('an initial EF5 site interpretation; the separate retained NCEI narrative',
             'an initial EF5 site interpretation. The separate retained NCEI narrative', 1),
            ('incident-command paragraph, on-site forecasters and reported shifts.',
             'incident command paragraph, forecasters on site and reported shifts.', 1),
            ('an incident-command post first established',
             'an incident command post first established', 1),
            ('The agency reports on-site meteorologists working from',
             'The agency reports meteorologists working on site from', 1),
            ('no separate time-zone label.',
             'no separate time zone label.', 1),
            ('Attributed source wording; no surveyed point or camera registration.',
             'Attributed source wording, with no surveyed point or camera registration.', 1),
            ('Original upper-left date, clock, position and bearing annotations remain visible.',
             'Original date, clock, position and bearing annotations at the upper left remain visible.', 2),
            ('The visible annotation is source-reported and uncalibrated.',
             'The visible annotation is reported by the source and uncalibrated.', 1),
            ('The complete returned 800-pixel version does not establish original sensor-image framing.',
             'The complete returned version, 800 pixels wide, does not establish the framing of the original '
             'sensor image.', 1),
            ('Source photo-group introduction and baked-in image label.',
             "The source's introduction to the photo group and the label baked into the image.", 1),
            ('Complete metadata-stripped publication copies independently viewed during authoring.',
             'Complete publication copies, stripped of metadata, independently viewed during authoring.', 2),
            ('Pixel equality and full-frame preservation are recorded',
             'Pixel equality and preservation of the full frame are recorded', 2),
            ('or historical-clock alignment is inferred.',
             'or alignment with a historical clock is inferred.', 1),
            ('This is a following-day aftermath view.',
             'This is an aftermath view from the following day.', 1),
            ('NWS Damage Photos group introduction; no capture hour or independently checked clock.',
             'NWS Damage Photos group introduction, with no capture hour or independently checked clock.', 1),
            ('Exact complete bruce_command.jpg; Decision Support caption credits',
             'Exact complete bruce_command.jpg. The Decision Support caption credits', 1),
            ('inside a fire-station bay.',
             'inside a fire station bay.', 2),
            ('The caption supplies the reported day; exact exposure clock,',
             'The caption supplies the reported day. The exact exposure clock,', 1),
        ),
    }, {
        'previous_file': 'archive/moore-2013-b598d0208963b633a6b4.json',
        'previous_wire': '16df878f27f67ff65065c30c1608387060b6048fcf0c9c52763d622bf498c858',
        'previous': 'b598d0208963b633a6b43af8f42209c67b96dda02760203b949d4abbc0423d85',
        'current_file': 'archive/moore-2013-a212b870115b7dda201e.json',
        'current_wire': 'b921c54d07c44d072b9f5a2fa7cd99c2ddd99fe2867ba8e05e4d4259264be244',
        'current': 'a212b870115b7dda201e55d3d6de37a20aa39cab3c179c065e69c72b76d70fa0',
        'previous_history_file': 'archive/moore-2013-history-f0e287d3dda352c1c14b.json',
        'previous_history_wire': '1960d2bafd0f255e315e33a801fdb9bb332f412d0362a95e9920022660d928c6',
        'history_file': 'archive/moore-2013-history-bb9d59a3ee2bde91aba5.json',
        'history_wire': 'd9bec33bf3e75130ef1cb46ee56959a492069f608c3edc6078e2013f601a4d75',
        'previous_index_sha256': '840a1cf5e93b83edba638fee9bf6120cf847c451c16731e3e79925cfa70b6982',
        'current_index_sha256': '932be73a677e17ad429eb78a53e477c518992a2a24dde87f6e27e1562b5a547b',
        'candidate_sha256': 'afa8d954da70fd5073344d348bbe60e8e272c48791ff646e58817af965c162f0',
        'strings': 2,
        'names': ('Newcastle-Moore', 'McClain', 'Cleveland', 'NWS'),
        # The notes that say why a source record belongs to the event. The catalogue repeats them.
        'recasts': (
            ('NWS whole-track account',
             'NWS account of the whole track', 2),
        ),
    }, {
        'previous_file': 'archive/moore-2013-a212b870115b7dda201e.json',
        'previous_wire': 'b921c54d07c44d072b9f5a2fa7cd99c2ddd99fe2867ba8e05e4d4259264be244',
        'previous': 'a212b870115b7dda201e55d3d6de37a20aa39cab3c179c065e69c72b76d70fa0',
        'current_file': 'archive/moore-2013-898f21a9451f0d565d2c.json',
        'current_wire': '4bdce0462ef88479d268e986ff3fa0802f55f7f8be3dd8dd287b52270fd94e14',
        'current': '898f21a9451f0d565d2c301cba84872679f851932e8791e8649e8701704b15eb',
        'previous_history_file': 'archive/moore-2013-history-bb9d59a3ee2bde91aba5.json',
        'previous_history_wire': 'd9bec33bf3e75130ef1cb46ee56959a492069f608c3edc6078e2013f601a4d75',
        'history_file': 'archive/moore-2013-history-a91baf6cb2627f67f092.json',
        'history_wire': '67c81aa04233258eb501f7b86a05305f45433d1d89e81e2ae72083e7332b421a',
        'previous_index_sha256': '932be73a677e17ad429eb78a53e477c518992a2a24dde87f6e27e1562b5a547b',
        'current_index_sha256': 'aab805c77a4fb5905a9900799fac23ad2e537a60d7d8600a371a472482c5a9eb',
        'candidate_sha256': '086611b5d39058dab492bf956e96fe87d73e2aa8c60e24e12a57443a307b1291',
        'strings': 0,
        'names': ('Moore', 'NWS', 'Atlas'),
        # Each note stood after a reported value and now stands in the basis note beside it: the place or
        # clock, the value that stays, the note it loses, the basis note before, the sentence it gains
        # and how many rows hold it.
        'moved_notes': (
            (('observations', '*', 'place'),
             'Moore incident-command locations as described by NWS',
             '; no surveyed station or camera point.',
             'Attributed source wording, with no surveyed point or camera registration.',
             'No surveyed station or camera point is recorded.', 1),
        ),
        'recasts': (),
    }, {
        'previous_file': 'archive/moore-2013-898f21a9451f0d565d2c.json',
        'previous_wire': '4bdce0462ef88479d268e986ff3fa0802f55f7f8be3dd8dd287b52270fd94e14',
        'previous': '898f21a9451f0d565d2c301cba84872679f851932e8791e8649e8701704b15eb',
        'current_file': 'archive/moore-2013-77a05726a3541d9b70d8.json',
        'current_wire': '93c5455f6ffbf78c540f76578bc444a48bf30627f195ba3105dbf33fd775eb08',
        'current': '77a05726a3541d9b70d8cc7ca39ce6af894140801e18b0d84a276b20372410b6',
        'previous_history_file': 'archive/moore-2013-history-a91baf6cb2627f67f092.json',
        'previous_history_wire': '67c81aa04233258eb501f7b86a05305f45433d1d89e81e2ae72083e7332b421a',
        'history_file': 'archive/moore-2013-history-d37ea43eb8180aa30373.json',
        'history_wire': '4aca170ef7fa934ee1c8157764c13fe8b9b070acb09210b53526bcf89e26c9e0',
        'previous_index_sha256': 'aab805c77a4fb5905a9900799fac23ad2e537a60d7d8600a371a472482c5a9eb',
        'current_index_sha256': '757578669f8d008c5e70726deaf4841c594d799f0b0ef55d90714d3360fe2acd',
        'candidate_sha256': 'be88fbd23d656821cdcd2be2c272e7f62c4081de8cea224dcbbb8095454cfa53',
        'strings': 17,
        'names': ('NWS', 'Atlas'),
        # Review notes and notes on what was not reviewed.
        'prose_paths': (
            ('observations', '*', 'review'),
        ),
        # One basis note under a place.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
        ),
        # Each row gives the place or clock, the value that stays, the note it loses, the basis note before,
        # the sentence that note gains and how many rows hold it.
        'moved_notes': (
            (('media', '*', 'place'),
             'Briarwood Elementary School, attributed source caption.',
             ' Baked-in coordinates and bearing remain image annotations only.',
             'Source caption, group attribution and inspected complete image. No camera registration.',
             'The coordinates and the bearing printed in the image are annotations only.', 1),
            (('media', '*', 'place'),
             'Moore Medical Center in the background, looking ENE as reported by the caption.',
             ' Camera position unregistered.',
             'Source caption, group attribution and inspected complete image. No camera registration.',
             'The caption gives the direction of the view. It does not give the position of the camera.', 1),
            (('observations', '*', 'place'),
             'Moore incident-command locations',
             ' as described by NWS',
             'Attributed source wording, with no surveyed point or camera registration. No surveyed station or '
             'camera point is recorded.',
             'The command post was set up in a parking lot and then moved to a fire station, as described by NWS.', 1),
        ),
        'recasts': (
            ('Documentary interpretation, with no appearance or camera registration.',
             'Documentary interpretation, with no historical view tied to a known time and camera position.', 11),
            ('and no time, place or camera is registered.',
             'and no time, place or camera position is assigned.', 1),
            ('is not registered to Building 400 or its shelter spaces.',
             'has not been matched to Building 400 or its shelter spaces.', 1),
            ('Atlas alignment, raster registration, optical tornado outline,',
             'Atlas alignment, map position of the radar image, optical tornado outline,', 2),
            ('No registered camera, independently synchronized optical observation,',
             'No camera tied to a known time and position, independently synchronized optical observation,', 1),
            ('Attributed source wording, with no surveyed point or camera registration. No surveyed station or '
             'camera point is recorded.',
             'Attributed source wording, with no surveyed point or camera position.', 1),
        ),
    }),
    'tuscaloosa-birmingham-2011': ({
        'previous_file': 'archive/tuscaloosa-birmingham-2011-8f81c2eb355da5d9dc72.json',
        'previous_wire': '22b204454d86d3b7891bc307aa5b90395278d893db4ac25f4aeb852798da0d5d',
        'previous': '8f81c2eb355da5d9dc72d27aaf7ee0a77036472a974d72ffe9d012a1be9e3097',
        'current_file': 'archive/tuscaloosa-birmingham-2011-7b36033b05d4a9ec154b.json',
        'current_wire': 'fcba5e6a31ccb94b56cf6f028b7ab219821b0edd9fe03202648085459fe634e5',
        'current': '7b36033b05d4a9ec154b07882927a0f909c7df8944b5cdb54c33f81ae7ff0a4f',
        'previous_history_file': 'archive/tuscaloosa-birmingham-2011-history-deeae5f97fe06b23ac9d.json',
        'previous_history_wire': '4f16f0969da5f128cce54e8a359792d5f9c63210ebd700920ca5ff32a17927a4',
        'history_file': 'archive/tuscaloosa-birmingham-2011-history-80c99bb1c5f6db325739.json',
        'history_wire': '93de14243cc186801a0614c6c9907be88df8adcf65954f361e54eb292df7cc06',
        'previous_index_sha256': '0657c643a708070c372a311e791e0f5a6fbff7c03fa27e39a6b481954ff383b8',
        'current_index_sha256': '08cc5e674e1c91906ebc5d35e916d66d4879f5a66d973e4aa1f2b1409c02cd6b',
        'candidate_sha256': '1ac330aad61251e141444ee9fd7ed28935eab87e31d805c453b8a9842f8ee8e7',
        'strings': 184,
        # The first recast of this dossier. Every name in reader prose keeps its count.
        'names': (
            'Tuscaloosa', 'Birmingham', 'Jefferson', 'Greene', 'Alabama', 'Atlas', 'NWS', 'NOAA', 'NESDIS', 'NASA',
            'USGS', 'NCEI', 'FEMA', 'KBMX', 'BMX', 'GOES', 'EO-1', 'Landsat', 'ArcGIS', 'Web Map',
            'TCLBHM_Swath_7451', 'TCLBHM_Points_1947', 'EF4', 'EF-4', 'UTC', 'CDT', 'CST-6', 'PDF', 'PNG', 'GIF',
            'XMP', 'EXIF', 'RGB', 'HTTP 403', 'SHA256', 'SHA-256', 'API', 'Figure', 'Table', 'Karstens',
            'Rosolowski', 'John Brown', 'Mike Wilhelm', 'Interstate 65', 'McDonald Chapel',
            'Hazardous Weather Outlooks', 'Days Two Through Seven', 'Day One', 'MM:SS', '9KjWtBrEYHY', '5ohIVzIZLuQ',
            '0deae8ed1989461faf99b315bb0e3126', 'source_inconclusive', 'playableInEmbed', 'E2775', 'E2777', 'E2780',
            'April', 'February',
        ),
        # The locators, reviews, revisions, titles, route labels and the summary the recast also reaches.
        'prose_paths': (
            ('summary',),
            ('routes', '*', 'label'),
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('sources', '*', 'title'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('observations', '*', 'review', 'falsifiers'),
            ('media', '*', 'locator'),
            ('media', '*', 'review'),
            ('media', '*', 'review', 'unreviewed'),
            ('media', '*', 'title'),
        ),
        # Place bases, one publication note and alt texts. The clock strings keep their words.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('media', '*', 'place', 'basis'),
            ('media', '*', 'time', 'publication'),
            ('media', '*', 'transformation', 'alt'),
        ),
        # Five reported places lose a note of the museum. Four of their basis notes are also recast here.
        'moved_notes': (
            (('media', '*', 'place'),
             'Source-associated with the Tuscaloosa-Birmingham damage corridor.',
             ' Raster is unregistered in Atlas; no coordinate or camera viewpoint assigned.',
             'Primary source association only. No registration or measurement from visual resemblance.',
             'The raster is unregistered in Atlas, and no coordinate or camera viewpoint is assigned.', 1),
            (('observations', '*', 'place'),
             'Source-associated roadside/parking-lot view',
             '; reported camera context is retained separately.',
             'Partial published appearance; no calibrated frame viewpoint.',
             'The reported camera context is retained separately.', 4),
        ),
        # Every replaced phrase, its replacement and how often it stands in the dossier.
        'recasts': (
            ('Attributed source text only; no registered point.',
             'Attributed source text only, with no registered point.', 6),
            ('Source event association only; camera and feature coordinates remain unregistered.',
             'Source event association only. Camera and feature coordinates remain unregistered.', 1),
            ('Exact original publication identified by source card; inspection scope is recorded separately.',
             'Exact original publication identified by source card. Inspection scope is recorded separately.', 1),
            ('Camera calibration, physical size, continuity, structure-failure order and historical appearance '
             'registration remain unestablished.',
             'Camera calibration, physical size, continuity, the order of structure failures and the time and '
             'camera position of the historical appearance remain unestablished.', 1),
            ('Full video, audio, unsettled requested samples, camera-original files and historical registration.',
             'Full video, audio, unsettled requested samples, original camera files and the historical time '
             'and camera position.', 1),
            ('Ordinary watch-page access and exact playable metadata inspected October 12, 2026.',
             'Ordinary watch page access and exact playable metadata inspected October 12, 2026.', 1),
            ('Further seeks timed out; no challenge or access control was bypassed.',
             'Further seeks timed out. No challenge or access control was bypassed.', 1),
            ('Original camera-file identity and complete edit lineage are unestablished.',
             'The identity of the original camera file and the complete edit lineage are unestablished.', 1),
            ('Copyright remains with its owners; this is not a republishing license.',
             'Copyright remains with its owners. This is not a republishing license.', 1),
            ('download link and current source-page date labels; complete linked returned display inspected October '
             '7, 2026 UTC.',
             'download link and current date labels of the source page. Complete linked returned display '
             'inspected October 7, 2026 UTC.', 1),
            ('Complete linked source display: [1108, 577]; primary page download link. Not raw instrument data.',
             'Complete linked source display: [1108, 577]. Primary page download link. Not raw instrument '
             'data.', 1),
            ('Exact original-publication video ID 9KjWtBrEYHY.',
             'Exact video ID of the original publication, 9KjWtBrEYHY.', 1),
            ('Camera-original identity and edit lineage are unestablished.',
             'The identity of the camera original and the edit lineage are unestablished.', 1),
            ('Requested 120-second sample did not settle within the retained 10-second limit; source_inconclusive '
             'remains the worker result.',
             'Requested sample at 120 seconds did not settle within the retained limit of 10 seconds, and '
             'source_inconclusive remains the worker result.', 1),
            ('Storm-relative velocity at the same reported time',
             'Storm relative velocity at the same reported time', 1),
            ('NWS: use of government and third-party data and products',
             'NWS: use of government and third party data and products', 1),
            ('NWS Birmingham: what reflectivity and storm-relative motion show',
             'NWS Birmingham: what reflectivity and storm relative motion show', 1),
            ('Birmingham pre-event Hazardous Weather Outlooks',
             'Birmingham Hazardous Weather Outlooks issued before the event', 1),
            ('Inspect the apartment-complex aftermath',
             'Inspect the apartment complex aftermath', 1),
            ('Read the pre-event outlook progression',
             'Read the progression of outlooks issued before the event', 1),
            ('Inspect the rail-car aftermath',
             'Inspect the rail car aftermath', 1),
            ('Continue the field-survey account',
             'Continue the field survey account', 1),
            ('0.5-degree',
             '0.5 degree', 5),
            ('storm-relative velocity',
             'storm relative velocity', 4),
            ('Official parent-linked Web Map 0deae8ed1989461faf99b315bb0e3126 and two embedded feature collections.',
             'Official Web Map 0deae8ed1989461faf99b315bb0e3126, linked from its parent page, and two embedded '
             'feature collections.', 1),
            ('Days Two Through Seven; April',
             'Days Two Through Seven. April', 4),
            ('Printed page 6, study area; pages 10 to 12, collection method and equipment.',
             'Printed page 6, study area. Printed pages 10 to 12, collection method and equipment.', 1),
            ('PDF page 10/E2777; geolocation method, PDF page 8/E2775.',
             'PDF page 10/E2777. Geolocation method, PDF page 8/E2775.', 1),
            ('PDF page 13/E2780; printed',
             'PDF page 13/E2780. Printed', 4),
            ('radar and damage-image captions.',
             'radar and damage image captions.', 1),
            ('beam-height limits and storm-motion subtraction.',
             'beam height limits and storm motion subtraction.', 1),
            ('camera/GPS synchronization and damage-based estimates.',
             'camera/GPS synchronization and estimates based on damage.', 1),
            ('Web Map item 0deae8ed1989461faf99b315bb0e3126; embedded TCLBHM_Swath_7451',
             'Web Map item 0deae8ed1989461faf99b315bb0e3126. Embedded TCLBHM_Swath_7451', 1),
            ('PDF pages 8–10 and 13: methods',
             'PDF pages 8 to 10 and 13: methods', 1),
            ('No raw-radar, quantitative velocity',
             'No raw radar, quantitative velocity', 2),
            ('EXIF-only removal verified against the private original',
             'Removal of only EXIF verified against the private original', 1),
            ('Pixels, caption, rights and EXIF-only preservation independently reviewed.',
             'Pixels, caption, rights and preservation with only EXIF removed independently reviewed.', 2),
            ('exact caption and item-specific institutional reuse basis independently reviewed.',
             "exact caption and the item's own institutional reuse basis independently reviewed.", 1),
            ('EXIF-only splice, retained coding/scan equality and full decoded RGB equality checked.',
             'Retained coding/scan equality, full decoded RGB equality and the splice that removes only EXIF '
             'checked.', 1),
            ('Exact source identity and conservative item-specific reuse basis recorded.',
             'Exact source identity and a conservative reuse basis, specific to the item, recorded.', 1),
            ('Independent retained-file/type/coordinate comparison of all 206 features; original map data and '
             'policy inspected.',
             'Independent retained file/type/coordinate comparison of all 206 features. Original map data and '
             'policy inspected.', 3),
            ('No map-provider rendering,',
             'No map provider rendering,', 3),
            ('Different narrative distances remain source-labeled.',
             'Different narrative distances remain labeled with their sources.', 1),
            ('No figure-pixel, raw-data, surveyed-coordinate or historical appearance acceptance is claimed.',
             'No acceptance of figure pixels, raw data, surveyed coordinates or historical appearance is '
             'claimed.', 1),
            ('A conflicting source-edition comparison would reject exact exposure correspondence; disagreeing '
             'independently checked landmarks would downgrade the reported location; a conflicting independent UTC '
             'anchor would reject an alignment.',
             'A conflicting comparison of source editions would reject exact exposure correspondence. '
             'Disagreeing independently checked landmarks would downgrade the reported location. A conflicting '
             'independent UTC anchor would reject an alignment.', 5),
            ('impact-time reconstruction',
             'impact time reconstruction', 4),
            ('Retained source-provenance SHA256',
             'Retained source provenance SHA256', 1),
            ('no publication or last-revision date established.',
             'no publication or last revision date established.', 1),
            ('; compilation publication and revision dates not established.',
             '. Compilation publication and revision dates not established.', 1),
            ('Current author-hosted PDF text inspected; no retained byte identity',
             'Current PDF text, as hosted by an author, inspected. No retained byte identity', 1),
            ('; The current source page is labeled',
             '. The current source page is labeled', 1),
            ('modified February 25, 2026; not a recovered 2011 revision.',
             'modified February 25, 2026, not a recovered 2011 revision.', 1),
            ('; data SHA256',
             '. Data SHA256', 1),
            ('Exact public upload identity; metadata reports',
             'Exact public upload identity. Metadata reports', 1),
            ('Its private 549 by 412 player-element PNG is rendered presentation pixels, not original decoded '
             'source-frame bytes.',
             'Its private 549 by 412 PNG of the player element is rendered presentation pixels, not original '
             'decoded source frame bytes.', 1),
            ('not camera-original frame files.',
             'not original camera frame files.', 1),
            ('This pins the inspected publication edition; it does not identify camera-original frames.',
             'This pins the inspected publication edition. It does not identify original camera frames.', 1),
            ('It retains both ten-year and fifteen-year relative wording,',
             'It retains relative wording for both ten years and fifteen years,', 1),
            ('or physical-site check established.',
             'or physical site check established.', 1),
            ('an event-date label is unresolved.',
             'an event date label is unresolved.', 2),
            ('Caption-level event context',
             'Event context at caption level', 2),
            ('No camera or visible-feature coordinates inferred.',
             'No camera or visible feature coordinates inferred.', 1),
            ('Author-reported Table 2 location; map adapted from Karstens 2013.',
             'Table 2 location reported by the authors. Map adapted from Karstens 2013.', 1),
            ('Partial published appearance; no calibrated frame viewpoint.',
             'Partial published appearance, with no calibrated frame viewpoint.', 4),
            ('debris-covered building footprints and remaining wall or roof portions beside loop roads',
             'building footprints covered in debris, and remaining wall or roof portions, beside loop roads', 2),
            ('light-colored rail cars',
             'rail cars of a light color', 1),
            ('a one-kilometer scale.',
             'a one kilometer scale.', 1),
            ('dark curving river shapes; no labels, legend or scale are printed.',
             'dark curving river shapes. No labels, legend or scale are printed.', 1),
            ('Three annotated video-frame panels',
             'Three annotated video frame panels', 1),
            ('are retained; the publication says the times are estimated.',
             'are retained. The publication says the times are estimated.', 1),
            ('Individual linked-image creators remain separately unqualified.',
             'Individual creators of the linked images remain separately unqualified.', 1),
            ('Source-reported maker/copyright claimant, with no independent complete-rights verification.',
             'Maker/copyright claimant as reported by the source, with no independent verification of complete '
             'rights.', 1),
            ('belongs to this presentation; no biography',
             'belongs to this presentation. No biography', 1),
            ('limited to the published figure panel; no full-recording ownership',
             'limited to the published figure panel. No ownership of the full recording', 1),
            ('It adds complex-scale context beside the neighborhood view.',
             'Beside the neighborhood view, it adds context at the scale of the complex.', 1),
            ('The apartment-complex description comes from the survey caption.',
             'The apartment complex description comes from the survey caption.', 1),
            ('Train-bridge description comes from the caption.',
             'Train bridge description comes from the caption.', 1),
            ('and cloud-obscured areas make',
             'and areas obscured by cloud make', 1),
            ('a diagonal warm-colored band',
             'a diagonal band of warm color', 1),
            ('a source-derived static overview and optional map/list',
             'a static overview, derived from the source, and an optional map/list', 1),
            ('The opening paused presentation was inspected; a later requested sample did not settle.',
             'The opening paused presentation was inspected. A later requested sample did not settle.', 1),
            ('Three published film-frame panels',
             'Three published film frame panels', 1),
            ('pier-and-beam homes',
             'pier and beam homes', 1),
            ("The survey's whole-track rating is EF4,",
             "The survey's rating for the whole track is EF4,", 1),
            ('The importer retains standard-time labels',
             'The importer retains standard time labels', 1),
            ('strong, long-tracked tornadoes',
             'strong tornadoes with long tracks', 1),
            ('The April 27 early-morning outlook',
             'The April 27 early morning outlook', 1),
            ('a six-mile study segment with a half-mile-wide buffer.',
             'a study segment of six miles with a buffer half a mile wide.', 1),
            ('The overall 80.68-mile length and 2,600-yard maximum use the source popup units.',
             'The overall length of 80.68 miles and maximum of 2,600 yards use the source popup units.', 1),
            ('with mixed individual ratings; 14 EF4 accounts',
             'with mixed individual ratings. 14 EF4 accounts', 1),
            ('approximately 150–200 m from the damage-path centerline.',
             'approximately 150 to 200 m from the centerline of the damage path.', 1),
            ('not a frame-specific distance to a visible funnel.',
             'not a distance to a visible funnel for a specific frame.', 1),
            ('is reported to agree with Karstens 2013; Atlas has not',
             'is reported to agree with Karstens 2013. Atlas has not', 1),
            ('at the printed video-relative label 04:22.',
             'at the printed label 04:22, which is relative to the video.', 1),
            ('at the printed video-relative label 04:27.',
             'at the printed label 04:27, which is relative to the video.', 1),
            ('at the printed video-relative label 04:30.',
             'at the printed label 04:30, which is relative to the video.', 1),
            ('at the printed video-relative label 04:32.',
             'at the printed label 04:32, which is relative to the video.', 1),
            ('private-sector ideas',
             'private sector ideas', 1),
            ('a long-term recovery effort',
             'a long term recovery effort', 1),
            ('small-business loan information',
             'small business loan information', 1),
            ('tornado-related injuries',
             'injuries related to the tornado', 1),
            ('This is one source-labeled raster snapshot.',
             'This is one raster snapshot labeled by the source.', 2),
            ('not a storm-motion interval',
             'not a storm motion interval', 1),
            ('street-level damage',
             'damage at street level', 1),
            ('No complete-clip or audio review.',
             'No review of the complete clip or of the audio.', 1),
            ('its camera-original frames',
             'its original camera frames', 1),
            ('or an exhibit-clock alignment.',
             'or an alignment with the exhibit clock.', 1),
            ('continuous-motion sequence',
             'continuous motion sequence', 1),
            ('and county-specific fields.',
             'and fields specific to each county.', 1),
            ('minute-by-minute track',
             'minute by minute track', 1),
            ('visible-funnel size',
             'visible funnel size', 1),
            ('The wind estimate is damage-based,',
             'The wind estimate is based on damage,', 1),
            ('is not condensation-funnel diameter and does not establish time-varying optical appearance.',
             'is not condensation funnel diameter and does not establish optical appearance that varies with '
             'time.', 1),
            ('city-name omissions',
             'omissions of city names', 1),
            ('from an outbreak-wide average.',
             'from an average for the whole outbreak.', 1),
            ('Standard-time conversion explains the one-hour clock-label difference',
             'Standard time conversion explains the one hour difference in clock labels', 1),
            ('field-accuracy bound',
             'field accuracy bound', 1),
            ('106 legacy full-image links',
             '106 legacy links to full images', 1),
            ('camera-original lineage',
             'lineage of the camera original', 6),
            ('Paper-selected panels are discrete samples; no continuous',
             'Panels selected by the paper are discrete samples. No continuous', 5),
            ('damage-causality measurements',
             'damage causality measurements', 4),
            ('impact-time map',
             'impact time map', 1),
            ('mixes ten-year and fifteen-year wording,',
             'mixes wording for ten years and fifteen years,', 1),
            ('are source-reported page text.',
             'are page text reported by the source.', 1),
            ('county-record casualty totals',
             'county record casualty totals', 1),
            ('The time-zone label is not printed',
             'The time zone label is not printed', 1),
            ('have recorded original-pixel, attribution and item-specific hosting-basis inspections.',
             'have recorded inspections of original pixels, attribution and the hosting basis specific to each '
             'item.', 1),
            ('One bounded original-file retrieval returned',
             'One bounded retrieval of the original file returned', 1),
            ('Current generated source-detail records',
             'Current generated source detail records', 1),
            ('No fresh source-file download.',
             'No fresh source file download.', 1),
            ('public-domain exceptions, alteration, no-endorsement and third-party limitations read.',
             'public domain exceptions, alteration, nonendorsement and third party limitations read.', 1),
            ('single-frame GIFs inspected separately.',
             'single frame GIFs inspected separately.', 1),
            ('This is product-method context,',
             'This is product method context,', 1),
            ('and source-specific reuse basis were checked.',
             'and the reuse basis specific to the source were checked.', 1),
            ('Pixels, caption and item-specific rights independently reviewed',
             "Pixels, caption and the item's own rights independently reviewed", 1),
            ('NWS agency/third-party policy',
             'NWS policy on agency and third party material', 2),
            ('This is a still-image review,',
             'This is a still image review,', 1),
            ('read October 12, 2026; eight areas',
             'read October 12, 2026. Eight areas', 1),
            ('map reuse and study-specific permissions checked.',
             'map reuse and permissions specific to the study checked.', 1),
            ('raw-frame correspondence',
             'raw frame correspondence', 1),
            ('Recovery-plan descriptions and resident-requested facilities read.',
             'Recovery plan descriptions and facilities requested by residents read.', 1),
            ('any complete victim-name list not inspected.',
             'any complete list of victim names not inspected.', 1),
            ('NWS government-content and third-party exceptions were read separately.',
             'NWS government content and third party exceptions were read separately.', 1),
            ('Source-linked government report text and attributed interpretation.',
             'Government report text linked to its source, and attributed interpretation.', 1),
            ('third-party photographs',
             'third party photographs', 1),
            ('No separate third-party source or copyright credit',
             'No separate third party source or copyright credit', 1),
            ('This item-specific decision does not clear',
             'This decision, specific to these items, does not clear', 1),
            ('Item-specific hosting basis: embedded',
             'Hosting basis specific to the item: embedded', 1),
            ('third-party credit',
             'third party credit', 2),
            ('a public-domain default',
             'a public domain default', 2),
            ('third-party products',
             'third party products', 4),
            ('Attribution retained; no government endorsement implied.',
             'Attribution retained. No government endorsement implied.', 1),
            ('Item-specific agency-material inference from',
             'Inference of agency material, specific to the item, from', 4),
            ('No third-party images or page design reused.',
             'No third party images or page design reused.', 1),
            ('Photographer employment and rights-holder identity unknown.',
             'Photographer employment and rights holder identity unknown.', 1),
            ('Item-specific agency-material basis: NOAA NESDIS',
             'Agency material basis specific to the item: NOAA NESDIS', 1),
            ('third-party copyright',
             'third party copyright', 2),
            ('separately credited third-party material',
             'separately credited third party material', 1),
            ('its dimension-only XMP were inspected; no conflicting',
             'its XMP, which holds dimensions only, were inspected. No conflicting', 1),
            ('not all USGS-hosted media.',
             'not all media hosted by USGS.', 1),
            ('Item-specific NWS agency data shown through',
             'NWS agency data specific to the item, shown through', 1),
            ('Credited public-domain agency data under https://www.weather.gov/disclaimer; no endorsement.',
             'Credited public domain agency data under https://www.weather.gov/disclaimer. No endorsement.', 1),
            ('Third-party basemap/imagery are separate.',
             'Third party basemap/imagery are separate.', 1),
            ('Standard original provider playback is used; no broadcast,',
             'Standard original provider playback is used. No broadcast,', 1),
            ('Item-specific published-figure reuse basis, with author',
             'Reuse basis for a published figure, specific to the item, with author', 1),
            ('credited to Jason Rosolowski; Figure 5',
             'credited to Jason Rosolowski. Figure 5', 1),
            ('physical width and complete circulation are unregistered.',
             'physical width and complete circulation have not been established.', 1),
            ('or registered geometry',
             'or geometry placed on a map', 2),
            ('No full-track extent, measured width, wind speed, rating, failure order, victim location, capture '
             'clock, time zone or geographic registration established.',
             'No full track extent, measured width, wind speed, rating, failure order, victim location, '
             'capture clock, time zone or placement on a map established.', 1),
            ('surveyed per-building boundary, instantaneous funnel width, wind speed or camera registration '
             'derived.',
             'surveyed boundary for each building, instantaneous funnel width, wind speed or camera time and '
             'position derived.', 1),
            ('nor a registered map overlay.',
             'nor an overlay placed on a map.', 1),
            ('No complete 80-mile footprint, exact boundary, shared registration with EO-1,',
             'No complete footprint of 80 miles, exact boundary, placement on the same map as EO-1,', 1),
            ('It adds no registered camera,',
             'It adds no camera tied to a known time and position,', 1),
            ('georeferenced polygon, camera registration or street-level wind measurement has been derived.',
             'georeferenced polygon, camera time and position or wind measurement at street level has been '
             'derived.', 1),
            ('register a camera',
             'tie a camera to a known time and position', 1),
            ('or historical appearance is registered.',
             'or historical appearance is tied to a known time and position.', 1),
            ('does not register its photographs from this description.',
             'does not tie its photographs to a known time and camera position from this description.', 1),
            ('No registered camera, continuously inspected video interval,',
             'No camera tied to a known time and position, continuously inspected video interval,', 1),
            ('not registered cameras or tornado-impact times.',
             'not tornado impact times or cameras tied to a known time and position.', 1),
            ('not a registered tornado point.',
             'not an established tornado point.', 1),
            ('No raw instrument product, continuous footage or independent geographic registration acquired.',
             'No raw instrument product, continuous footage or independent placement on a map acquired.', 1),
            ('No geographic replay or registered appearance is claimed.',
             'No geographic replay or appearance tied to a known time and camera position is claimed.', 1),
            ('No historical registration or physical-device acceptance claimed.',
             'No historical time and camera position or physical device acceptance is claimed.', 1),
            ('No historical registration or physical-device acceptance.',
             'No historical time and camera position or physical device acceptance.', 1),
            ('synchronized footage or historical registration claimed.',
             'synchronized footage or historical time and camera position claimed.', 1),
            ('source clock, registration and metric extent.',
             'source clock, known time and camera position, and metric extent.', 1),
            ('Camera-original footage, exact exposure correspondence, complete films, audio, independent clocks, '
             'camera calibration and historical appearance registration.',
             'Original camera footage, exact exposure correspondence, complete films, audio, independent '
             'clocks, camera calibration and the time and camera position of the historical appearance.', 1),
            ('No camera or appearance registration.',
             'No camera or appearance is tied to a known time and position.', 1),
            ('No damage-photo pixels, building registration or optical appearance inspected.',
             'No damage photo pixels, placement of buildings on a map or optical appearance inspected.', 1),
        ),
    }, {
        'previous_file': 'archive/tuscaloosa-birmingham-2011-7b36033b05d4a9ec154b.json',
        'previous_wire': 'fcba5e6a31ccb94b56cf6f028b7ab219821b0edd9fe03202648085459fe634e5',
        'previous': '7b36033b05d4a9ec154b07882927a0f909c7df8944b5cdb54c33f81ae7ff0a4f',
        'current_file': 'archive/tuscaloosa-birmingham-2011-79e5223eb73e6b5d43ca.json',
        'current_wire': 'd9b49e474d3e24ded89e5888113bb7a2c9f7a1d9e56a6b3c885991c6a7dc2ce0',
        'current': '79e5223eb73e6b5d43caa4636d89d3d833621f2c20e5bbed1d6ebe489fc823a5',
        'previous_history_file': 'archive/tuscaloosa-birmingham-2011-history-80c99bb1c5f6db325739.json',
        'previous_history_wire': '93de14243cc186801a0614c6c9907be88df8adcf65954f361e54eb292df7cc06',
        'history_file': 'archive/tuscaloosa-birmingham-2011-history-3e71b4ec509e1e3a6929.json',
        'history_wire': '74f212cc517cb3f3e77d02ae20841c6ace3cd36ec79ffd4a2bb3c25405a66f90',
        'previous_index_sha256': '08cc5e674e1c91906ebc5d35e916d66d4879f5a66d973e4aa1f2b1409c02cd6b',
        'current_index_sha256': '0b3a248b2a1e117fa49047ac110010456b86cc010adb83c701ab3c43eaf2e37d',
        'candidate_sha256': '3f229d6adccc811e109cdf979106376a1e2856762a953f8eb0b55150f90cc1df',
        'strings': 34,
        'names': ('Atlas', 'NWS', 'CDT', 'HTTP 403', 'Table', 'Birmingham', 'December'),
        # Locators, review notes and two source revisions.
        'prose_paths': (
            ('sources', '*', 'locator'),
            ('sources', '*', 'revision'),
            ('observations', '*', 'locator'),
            ('observations', '*', 'review'),
            ('media', '*', 'review', 'unreviewed'),
        ),
        # Notes under a place, eight event times and one publication note.
        'held_notes': (
            ('observations', '*', 'place', 'basis'),
            ('observations', '*', 'time', 'event'),
            ('observations', '*', 'time', 'publication'),
            ('media', '*', 'place', 'basis'),
        ),
        # Four panels gave the museum's own view of the scene as their reported place. The caption of the figure
        # gives the place now. The sentence leaves out the two words that only said the view goes with the source.
        'setting_left': ('source', 'associated'),
        'corrected_places': tuple(('observations', 'rosolowski-2022-panel-' + letter,
                                   'Source-associated roadside/parking-lot view',
                                   'The Tuscaloosa tornado as it passed just north of the observer',
                                   'Partial published appearance, with no calibrated frame viewpoint. The reported '
                                   'camera context is retained separately.',
                                   'The museum supplies the setting of the view, a roadside or parking lot. The '
                                   'caption names no road and no parking lot.') for letter in 'abcd'),
        'recasts': (
            ('No ownership of the full recording or camera calibration inferred.',
             'No ownership of the full recording is inferred, and no camera calibration is derived.', 1),
            ("caption and the item's own rights independently reviewed",
             'caption and the reuse basis for this item independently reviewed', 1),
            ('the camera original',
             'the original camera file', 7),
            ('The storm system and its longer journey are not the same as this one tornado track.',
             'The longer path of the storm system is not the path of this one tornado.', 1),
            ('association. no new map point.',
             'association. No new map point.', 1),
            ('separate source clocks retained.',
             'Separate source clocks are retained.', 1),
            ('Point/Time. final damage progression.',
             'Point/Time. Final damage progression.', 1),
            ('survey text. no building geocoding.',
             'survey text. No building geocoding.', 3),
            ('arrival times at individual places unregistered.',
             'Arrival times at individual places are not established.', 3),
            ('whole-track maxima do not define minute-by-minute values.',
             'Maxima of the whole track do not define values for each minute.', 1),
            ('no warning polygon acquired or registered.',
             'No warning polygon was acquired or placed on a map.', 1),
            ('one example labeled 4:15 p.m. CDT by the assessment.',
             'The assessment labels one example 4:15 p.m. CDT.', 1),
            ('interviews 10 to 13 days later, with individual interview times unregistered.',
             'Interviews took place 10 to 13 days later, and the time of each one is not established.', 1),
            ('impacts and narrative. compare NWS survey summary',
             'impacts and narrative. Compare NWS survey summary', 1),
            ('source definitions. no individual fatality location.',
             'source definitions. No individual fatality location.', 1),
            ('unresolved. no casualty identity register',
             'unresolved. No casualty identity register', 1),
            ('unestablished. assessment December 2011.',
             'unestablished. Assessment December 2011.', 1),
            ('approximate times. assessment Table 1',
             'approximate times. Assessment Table 1', 1),
            ('source intervals. no camera or neighborhood registration.',
             'source intervals. No camera position or neighborhood location is assigned.', 1),
            ('original clock labels and intervals retained in the attributed account.',
             'Original clock labels and intervals are retained in the attributed account.', 1),
            ('HTTP 403. that item was not retried',
             'HTTP 403. That item was not retried', 1),
            ('Summary. complete written progression',
             'Summary. Complete written progression', 1),
            ('Birmingham. radar and damage image captions.',
             'Birmingham. Radar and damage image captions.', 1),
            ('2026. no publication or last revision date established.',
             '2026. No publication or last revision date established.', 1),
            ('No registration or measurement from visual resemblance. The raster is unregistered in Atlas, and no '
             'coordinate',
             'No alignment or measurement is taken from visual resemblance. The raster is not aligned to a map '
             'in Atlas, and no coordinate', 1),
        ),
    }),
}
# Only strings under these reader prose keys may be recast. The access note of a source is the
# inspection scope a visitor reads beside it.
PROSE_KEYS = {'access', 'account', 'basis', 'caption', 'clock_disposition', 'limits', 'lineage', 'rights',
              'rights_basis'}
# Without a held note of its own, a recast never reaches a time, a place, a status, the roles of a row or
# a transformation record. The provenance of the dossier is held apart from these, by its top level key.
HELD_KEYS = {'alignment', 'capture', 'video', 'time', 'place', 'status', 'transformation', 'roles'}
# An edge can name a note under a held key. These stay out of reach of every phrase all the same: a status
# and the roles of a row, and under any held key a clock value, a label or a value copied from a source,
# the role of a place and the recipe that records what was done to a file. A value a source reports is
# sealed with everything recorded under it but its basis note. A corrected place is the one exception, and
# corrected_places_put_back holds it.
SEALED_KEYS = {'status', 'roles'}
SEALED_LEAVES = {'checked_visible_vst_labels', 'label', 'page_reported_range', 'recipe', 'reported',
                 'reported_date', 'reported_utc', 'role', 'utc', 'visible_label'}
# The clocks that hold a value a source reports, as a place does. A note the museum wrote after such a
# value can move into the basis note beside it. The note began after a semicolon or as the next sentence,
# and what it becomes is one sentence or more of prose that ends in a full stop.
REPORTED_CLOCKS = ('event', 'capture', 'publication')
NOTE_START = re.compile(r'\A(?:; | )\S')
# The phrases of the museum's own that a move may cut off a value inside its sentence. Each stands here in full,
# because the end of a sentence can also be part of the place or the time a source gives.
QUALIFIERS = (', associated by the source caption', ' as described by NWS')
MOVED_SENTENCE = re.compile(r'\A[A-Z]\S*(?: \S+)+\.\Z')
# The words that deny something. A moved note keeps as many of them as it held.
DENIAL = re.compile(r'\b(?:no|not|never|none|nor|neither|without|cannot|un[a-z]+ed)\b', re.IGNORECASE)
DASH = re.compile(r'[\u2013\u2014]|\s-\s')
NUMBER = re.compile(r'\d+(?:[:.]\d+)*')
# Names a recast has to carry over as they stand.
NAMES = ('Nick Nolte', 'GoPro', 'Sony', 'HDR-PJ710V', 'GPS', 'Commons', 'JPEG', 'October')
ROW_KINDS = ('sources', 'observations', 'media', 'creators', 'records')
# Fields of the dossier itself, in the order the archive history lists their changes.
DOSSIER_FIELDS = ('title', 'coverage', 'summary', 'routes', 'reconstruction')
REVIEW_KEYS = ('basis', 'candidate_sha256', 'previous_dossier_sha256', 'reviewed_at')
# What a publication review holds. A first review has no older one to take its shape from.
REVIEW_SHAPE = {'reviewer_kind', *REVIEW_KEYS}


def canonical_text(doc):
    return json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def text_digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def canonical(doc):
    return text_digest(canonical_text(doc))


def entry_text(configuration, event):
    """The canonical JSON of one event's entry in the text of a configuration file."""
    entry, = [item for item in json.loads(configuration) if item['id'] == event]
    return canonical_text(entry)


def seed_path(file):
    """The file an edge reads for a seed file name.

    The configuration file under its own name stands for the retained copy of the whole file. An entry of
    it is read from the file as it is now, and so is every other seed file.
    """
    return WHOLE_CONFIGURATION if file == CONFIGURATION else file.partition('#')[0]


def seed_text(file, root=ROOT):
    """The text an edge holds one seed file to, which is canonical JSON for an entry of the configuration file."""
    text = (root / seed_path(file)).read_bytes().decode('utf-8')
    name, mark, event = file.partition('#')
    if not mark:
        return text
    if name != CONFIGURATION:
        raise AssertionError('Only the configuration file is listed by its entries: ' + file)
    return entry_text(text, event)


def _bound(case, root, file, wire, logical=None):
    raw = (root / 'web' / file).read_bytes()
    case.assertEqual(hashlib.sha256(raw).hexdigest(), wire,
                     'Immutable reviewed recast bytes changed: ' + file)
    doc = json.loads(raw)
    if logical is not None:
        case.assertEqual(canonical(doc), logical, 'Immutable recast logical identity changed')
    return doc


def keeps_its_values(case, old, new, names=()):
    """A named replacement keeps the digits of its phrase in order and every held name. It cannot judge meaning.

    names are the ones an edge adds for its own event.
    """
    case.assertNotEqual(old, new, 'A named recast must change its phrase: ' + old)
    case.assertEqual(NUMBER.findall(new), NUMBER.findall(old), 'A recast keeps every number of its phrase: ' + old)
    for name in NAMES + tuple(names):
        case.assertEqual(new.count(name), old.count(name), 'A recast keeps every name of its phrase: ' + name)


def recast(text, recasts, used=None):
    """text with every named phrase replaced, counting each replacement in used."""
    for index, (old, new, _) in enumerate(recasts):
        hits = text.count(old)
        if hits:
            if used is not None:
                used[index] = used.get(index, 0) + hits
            text = text.replace(old, new)
    return text


def reworded(value, recasts):
    """value with every named phrase replaced in each of its strings."""
    if isinstance(value, dict):
        return {key: reworded(item, recasts) for key, item in value.items()}
    if isinstance(value, list):
        return [reworded(item, recasts) for item in value]
    return recast(value, recasts) if isinstance(value, str) else value


def admitted_path(path, patterns):
    """Whether path is one of the extra prose places an edge names. A star stands for a list position only."""
    return any(len(path) == len(pattern) and all(
        isinstance(part, int) if want == '*' else part == want for part, want in zip(path, pattern))
        for pattern in patterns)


def sealed(path):
    """Whether no phrase may change the string at path, whatever its edge names. path may hold stars for list positions.

    A value a source reports is sealed with everything recorded under it. Only the basis note beside it is the
    museum's own sentence.
    """
    keys = [part for part in path if isinstance(part, str) and part != '*']
    under_reported = 'reported' in keys[:-1] and keys[-1] != 'basis'
    return bool(SEALED_KEYS & set(keys)) or keys[-1] in SEALED_LEAVES or under_reported


def holds_reported(pattern):
    """Whether pattern names a place or a clock, the objects that hold a value a source reports."""
    return len(pattern) >= 3 and (pattern[-1] == 'place' or (
        pattern[-2] == 'time' and pattern[-1] in REPORTED_CLOCKS))


def objects_at(doc, pattern, path=()):
    """Every (path, value) of doc at pattern. A star stands for each position of a list."""
    if len(path) == len(pattern):
        yield path, doc
    elif pattern[len(path)] == '*':
        if isinstance(doc, list):
            for index, item in enumerate(doc):
                yield from objects_at(item, pattern, path + (index,))
    elif isinstance(doc, dict) and pattern[len(path)] in doc:
        yield from objects_at(doc[pattern[len(path)]], pattern, path + (pattern[len(path)],))


def value_at(doc, path):
    """The value of doc at an exact path, or None where the path does not lead."""
    for part in path:
        if isinstance(doc, dict) and part in doc:
            doc = doc[part]
        elif isinstance(doc, list) and isinstance(part, int) and part < len(doc):
            doc = doc[part]
        else:
            return None
    return doc


def moved_note_basis(basis, sentence):
    """The basis note after a move: the note as it was, kept whole, and the moved sentence after it."""
    return sentence if basis is None else basis + ' ' + sentence


def moved_notes_put_back(case, spec, previous, view, names=()):
    """Put every note the edge moves back into its reported value in view, and return the paths of those values.

    The museum once wrote a note of its own after a value a source reports, in
    the same string. An edge names the place or clock, the value that stays,
    the note the value loses, the basis note as it was and the sentence it
    gains. The value is the old string up to the note, so the reported words
    keep their bytes. The sentence keeps the numbers of the note, the names
    the edge lists and as many words of denial. Its other words are held by
    the pinned version alone. Every object at the named place that held the
    value with its note has to have moved it. With each move undone here, the
    comparison that follows still fails on any other change to a time or a
    place. Where the edge also names a phrase of the basis note, the note
    gains the sentence after its recast words, and that comparison holds the
    recast to the rule of a held note.

    A phrase listed in QUALIFIERS may move the same way, and the sentence
    repeats every one of its words in order.
    """
    paths = []
    for at, value, note, basis, sentence, count in spec.get('moved_notes', ()):
        where = '/'.join(at)
        case.assertTrue(holds_reported(at), 'A moved note leaves the reported value of a place or a clock: ' + where)
        case.assertTrue(value and value == value.strip(), 'A move names the value that stays exactly: ' + where)
        if note in QUALIFIERS:
            rest = iter(re.findall(r'\w+', sentence))
            case.assertTrue(all(word in rest for word in re.findall(r'\w+', note)),
                            'A moved qualifier keeps its words in order: ' + where)
        else:
            case.assertRegex(note, NOTE_START,
                             'A moved note begins after a semicolon or as the next sentence: ' + where)
            case.assertTrue(note.startswith('; ') or value[-1] in '.?!',
                            'A reported value ends at a semicolon or where its sentence ends: ' + where)
        case.assertRegex(sentence, MOVED_SENTENCE, 'A moved note becomes a sentence of prose: ' + where)
        case.assertNotIn(';', sentence, 'A moved note holds no semicolon in the basis note: ' + where)
        case.assertNotRegex(sentence, DASH, 'A moved note holds no dash in the basis note: ' + where)
        case.assertEqual(len(DENIAL.findall(sentence)), len(DENIAL.findall(note)),
                         'A moved note keeps every denial: ' + where)
        case.assertEqual(NUMBER.findall(sentence), NUMBER.findall(note),
                         'A moved note keeps every number: ' + where)
        for name in NAMES + tuple(names):
            case.assertEqual(sentence.count(name), note.count(name), 'A moved note keeps every name: ' + name)
        found = 0
        for path, old in objects_at(previous, at):
            if not isinstance(old, dict) or old.get('reported') != value + note:
                continue
            spot = where + ' at ' + '/'.join(map(str, path))
            new = value_at(view, path)
            case.assertIsInstance(new, dict, 'A move keeps the object that holds the value: ' + spot)
            case.assertEqual(old.get('basis'), basis, 'The basis note before a move is the one the edge names: ' + spot)
            case.assertEqual(new.get('reported'), value,
                             'A reported value keeps its words and loses only the named note: ' + spot)
            # The same edge may recast the basis note. The note then gains the sentence after its recast
            # words, and the recast goes back into the view for the comparison that follows.
            kept = None if basis is None else recast(basis, spec['recasts'])
            case.assertEqual(new.get('basis'), moved_note_basis(kept, sentence),
                             'The basis note keeps its words and gains the moved sentence: ' + spot)
            new['reported'] = old['reported']
            if basis is None:
                del new['basis']
            else:
                new['basis'] = kept
            found += 1
            paths.append(path + ('reported',))
        case.assertEqual(found, count, 'Each named note moves exactly as often as the edge counts: ' + where)
    return paths


def keeps_the_setting(sentence, value, left=()):
    """Whether sentence gives value as a setting the museum supplies.

    The setting of a tornado repeats the value whole. The setting of a view
    repeats the words of the value in their order, without the ones named in
    left, and adds no word but a and or. The word view stands in its beginning.
    """
    if not left:
        return sentence.startswith(SETTING + value + '. ')
    old = re.findall(r'[a-z0-9]+', value.lower())
    said = re.findall(r'[a-z0-9]+', sentence.removeprefix(VIEW_SETTING).partition('. ')[0].lower())
    kept = [word for word in old if word not in left and word != 'view']
    return (sentence.startswith(VIEW_SETTING) and set(left) <= set(old) and bool(kept)
            and [word for word in said if word not in ('a', 'or')] == kept)


def corrected_places_put_back(case, spec, previous, view):
    """Put every reported place the edge corrects back in view, and return the paths of those values.

    A reported place can say something its own source does not. An edge
    corrects such a value one row at a time, as (kind, row, value before,
    value now, basis note before, sentence). The basis note keeps its words
    and gains the sentence, which calls the value before the setting of the
    tornado or of the view, supplied by the museum, so a reader can still see
    what stood there.
    This rule cannot read the source. The record of the corrections quotes it,
    and a test holds each value now to that quotation. With each correction
    undone here, the comparison that follows still fails on every other change
    to a place.
    """
    paths, rows = [], spec.get('corrected_places', ())
    case.assertEqual(len({row[:2] for row in rows}), len(rows), 'An edge corrects the place of a row once')
    for kind, identity, value, now, basis, sentence in rows:
        where = kind + '/' + identity
        case.assertIn(kind, ('observations', 'media'), 'A corrected place belongs to a row that has one: ' + where)
        case.assertNotEqual(now, value, 'A correction changes the reported place: ' + where)
        case.assertRegex(now, r'\A\S(?:.*\S)?\Z', 'A corrected place holds a value: ' + where)
        case.assertNotRegex(now + sentence, ';', 'A correction holds no semicolon: ' + where)
        case.assertNotRegex(now + ' ' + sentence, DASH, 'A correction holds no dash: ' + where)
        case.assertRegex(sentence, MOVED_SENTENCE, 'A correction explains itself in prose: ' + where)
        case.assertTrue(keeps_the_setting(sentence, value, spec.get('setting_left', ())),
                        'The basis note calls the value before a setting the museum supplies: ' + where)
        found = [index for index, row in enumerate(previous[kind]) if row['id'] == identity]
        case.assertEqual(len(found), 1, 'A correction names one row of the dossier: ' + where)
        path = (kind, found[0], 'place')
        old, new = value_at(previous, path), value_at(view, path)
        case.assertIsInstance(new, dict, 'A correction keeps the object that holds the place: ' + where)
        case.assertEqual((old['reported'], old['basis']), (value, basis),
                         'A correction names the place and the basis note it found: ' + where)
        case.assertEqual(new.get('reported'), now, 'A corrected place is the value the edge names: ' + where)
        case.assertEqual(new.get('basis'), moved_note_basis(basis, sentence),
                         'The basis note keeps its words and says what the museum supplies: ' + where)
        new['reported'], new['basis'] = value, basis
        paths.append(path + ('reported',))
    return paths


def recast_paths(case, before, after, recasts, used, path=(), admitted=(), held=()):
    """Return the path of every recast string, failing on any other kind of change.

    A string may change under a reader prose key, or at one of the extra places
    in admitted, which only an edge that names them supplies. Under a held key
    it may change only at one of the notes in held, which is never a sealed
    place and always holds prose and not a single value.
    """
    where = '/'.join(map(str, path)) or 'dossier'
    case.assertIs(type(after), type(before), 'A recast edge keeps every JSON type: ' + where)
    if isinstance(before, dict):
        case.assertEqual(set(after), set(before), 'A recast edge keeps every key: ' + where)
        return [found for key in before for found in recast_paths(
            case, before[key], after[key], recasts, used, path + (key,), admitted, held)]
    if isinstance(before, list):
        case.assertEqual(len(after), len(before), 'A recast edge keeps every list length: ' + where)
        return [found for index, (old, new) in enumerate(zip(before, after))
                for found in recast_paths(case, old, new, recasts, used, path + (index,), admitted, held)]
    if not isinstance(before, str):
        case.assertEqual(after, before, 'A recast edge changes strings only: ' + where)
        return []
    counted = {}
    expected = recast(before, recasts, counted)
    if expected == before:
        case.assertEqual(after, before, 'A recast edge changes only the phrases it names: ' + where)
        return []
    case.assertNotEqual(path[0], 'provenance', 'A recast edge cannot change provenance: ' + where)
    if HELD_KEYS & set(path):
        case.assertTrue(admitted_path(path, held),
                        'A recast edge cannot change a time, a place, a status or a role: ' + where)
        case.assertFalse(sealed(path), 'No recast edge reaches a status, a role, a clock value, a source label '
                                       'or a recipe: ' + where)
        case.assertRegex(before, r'\S\s+\S', 'A held note an edge names holds prose, not a single value: ' + where)
    else:
        case.assertTrue(path[-1] in PROSE_KEYS or admitted_path(path, admitted),
                        'A recast edge may only change reader prose: ' + where)
    case.assertEqual(after, expected, 'A recast string is its predecessor with the named phrases replaced: ' + where)
    for index, hits in counted.items():
        used[index] = used.get(index, 0) + hits
    return [path]


def recast_history_changes(previous, paths):
    """The history rows these paths imply, in the order the archive history writes them.

    Row changes come first. A change to a field of the dossier itself, such as
    its summary, follows as one row per field, as the archive writes it.
    """
    rows, fields = {}, set()
    for path in paths:
        if path[0] in DOSSIER_FIELDS:
            fields.add(path[0])
            continue
        if path[0] not in ROW_KINDS:
            raise AssertionError('A recast path outside the dossier rows: ' + str(path))
        rows.setdefault((path[0], previous[path[0]][path[1]]['id']), set()).add(path[2])
    return [dict(kind=kind, id=identifier, change='updated', fields=sorted(rows[(kind, identifier)]))
            for kind in ROW_KINDS for identifier in sorted(i for k, i in rows if k == kind)] + [
        dict(kind='dossier', id=previous['id'], change='updated', fields=[field])
        for field in DOSSIER_FIELDS if field in fields]


def explain_recast(case, spec, previous, successor):
    """Explain the successor as its predecessor with the named phrases replaced, and return its changed paths.

    This step reads no pinned bytes, so it can be tried on a changed successor.
    """
    case.assertIn('publication_review', successor['provenance'], 'A reviewed version carries its publication review')
    new_review = successor['provenance']['publication_review']
    if spec.get('first_review') is True:
        # An authored dossier was published without a review. Its first reviewed version adds one.
        case.assertNotIn('publication_review', previous['provenance'],
                         'A first review follows a dossier that has none')
        case.assertEqual(set(new_review), REVIEW_SHAPE, 'A first publication review has the usual shape')
        old_review = None
    else:
        case.assertIn('publication_review', previous['provenance'], 'A later review follows a reviewed dossier')
        old_review = previous['provenance']['publication_review']
        case.assertEqual(set(new_review), set(old_review), 'Publication review shape is retained')
        case.assertEqual(new_review['reviewer_kind'], old_review['reviewer_kind'])
    case.assertEqual(new_review['reviewer_kind'], 'agent', 'The review keeps the reviewer kind the archive writes')
    case.assertEqual(new_review['previous_dossier_sha256'], spec['previous'], 'The review names the exact predecessor')
    case.assertEqual(new_review['candidate_sha256'], spec['candidate_sha256'],
                     'The review names the exact reviewed candidate')
    case.assertTrue(new_review['basis'].startswith(BASIS), 'The review names the wording recast')
    if spec.get('corrected_places'):
        case.assertIn('corrects the reported place of ', new_review['basis'],
                      'The review says that a reported place is corrected')
    for old, new, _ in spec['recasts']:
        keeps_its_values(case, old, new, spec.get('names', ()))
    view = copy.deepcopy(successor)
    if old_review is None:
        # Without its review the successor has to be the predecessor with the named phrases replaced,
        # so the review is the only thing this edge may add to the provenance.
        del view['provenance']['publication_review']
    else:
        for key in REVIEW_KEYS:
            view['provenance']['publication_review'][key] = old_review[key]
    # A seed file that changed with the edge has a new digest, and a dossier that names the file as an
    # input has to name that digest. No other input moves.
    old_inputs, new_inputs = previous['provenance'].get('inputs', {}), view['provenance'].get('inputs', {})
    for file, old_digest, new_digest in spec.get('seed_files', ()):
        case.assertNotEqual(new_digest, old_digest, 'A named seed file changes: ' + file)
        if file in old_inputs:
            case.assertEqual(old_inputs[file], old_digest, 'The predecessor names the seed it was built from: ' + file)
            case.assertEqual(new_inputs.get(file), new_digest,
                             'The successor names the seed that changed with it: ' + file)
            new_inputs[file] = old_digest
    # A dossier may stop listing a shared file whole and list its own entry of that file instead.
    for whole, whole_digest, part, part_digest in spec.get('input_parts', ()):
        case.assertEqual(part, whole + '#' + successor['id'], 'A dossier lists the entry of its own event: ' + part)
        case.assertEqual(old_inputs.get(whole), whole_digest, 'The predecessor listed the whole file: ' + whole)
        case.assertNotIn(whole, new_inputs, 'The successor lists the whole file no more: ' + whole)
        case.assertEqual(new_inputs.pop(part, None), part_digest,
                         'The successor names the digest of its own entry: ' + part)
        new_inputs[whole] = whole_digest
    # A note that moved out of a reported value goes back first, so every other rule reads the two
    # versions as if it had stayed.
    moved = moved_notes_put_back(case, spec, previous, view, spec.get('names', ()))
    corrected = corrected_places_put_back(case, spec, previous, view)
    used = {}
    held = tuple(spec.get('held_notes', ()))
    for pattern in held:
        case.assertTrue(HELD_KEYS & set(pattern) and not sealed(pattern),
                        'A held note is a place under a held key that is not sealed: ' + '/'.join(pattern))
    paths = recast_paths(case, previous, view, spec['recasts'], used,
                         admitted=spec.get('prose_paths', ()), held=held)
    reached = {tuple('*' if isinstance(part, int) else part for part in path) for path in paths}
    case.assertEqual({pattern for pattern in reached if HELD_KEYS & set(pattern)}, set(held),
                     'An edge names exactly the held notes it changes')
    case.assertEqual(len(paths), spec['strings'], 'The recast edge changes exactly its reviewed strings')
    case.assertEqual([used.get(index, 0) for index in range(len(spec['recasts']))],
                     [count for _, _, count in spec['recasts']],
                     'Each named phrase is replaced exactly as often as the edge counts')
    return paths + moved + corrected, new_review


@functools.lru_cache(maxsize=None)
def version_values(event):
    """What an edge may name as a value of a seed file: three sets, one for each way to name a version.

    They are the files, the dossier digests and the file digests of the
    versions in the published history of the event. The digest of a source
    file, the name of a history file and a version of another event stand in
    none of them.
    """
    index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
    file, = [row['history_file'] for row in index['events'] if row['id'] == event]
    versions = json.loads((ROOT / 'web' / file).read_bytes())['versions']
    return tuple(frozenset(version[key] for version in versions)
                 for key in ('file', 'dossier_sha256', 'file_sha256'))


def seed_values_put_back(case, spec, file, text):
    """text of one seed file with each value its edge names put back, and how many stood in it.

    A seed file may name the retained version of the dossier that a replay
    reads rows from. A phrase has to keep its numbers and a digest cannot, so
    an edge names such a value apart from its phrases, as (file, value before,
    value now, count). Both values name a version in the history of the event
    of the edge, and both in the same way: by its file, by the digest of the
    dossier or by the digest of the file. So no sentence, no number and no
    other digest of the file can change this way. The value now stands in the
    file exactly count times and the value before nowhere, so putting it back
    is exact.
    """
    hits = 0
    for name, old, new, count in spec.get('seed_values', ()):
        if name != file:
            continue
        case.assertNotEqual(old, new, 'A named seed value changes: ' + old)
        event = re.fullmatch(r'archive/(.+)-[0-9a-f]{20}\.json', spec['previous_file'])[1]
        case.assertTrue(any({old, new} <= values for values in version_values(event)),
                        'A named seed value names a version of its event: ' + old)
        case.assertGreater(count, 0, 'A named seed value stands in its file: ' + new)
        case.assertEqual((text.count(new), text.count(old)), (count, 0),
                         'A seed file holds each named value as often as its edge counts: ' + new)
        text, hits = text.replace(new, old), hits + count
    return text, hits


def seed_files_follow(case, spec, root=ROOT):
    """Hold every seed file an edge names to its pinned bytes and to the phrases of that edge.

    Each file has the digest the edge pins. Putting the old phrases back gives
    the digest it had before, so the file changed by those phrases and by
    nothing else. This reads the files as they are now, so it holds only while
    no later edge has changed them again. The whole configuration file is read
    from its retained copy. A value the edge names for the file goes back the
    same way. Returns how often each file holds a new phrase or a named value.
    """
    case.assertLessEqual({name for name, *_ in spec.get('seed_values', ())},
                         {file for file, *_ in spec.get('seed_files', ())},
                         'A seed value belongs to a seed file its edge names')
    counts = {}
    for file, old_digest, new_digest in spec.get('seed_files', ()):
        text, hits = seed_text(file, root), 0
        case.assertEqual(text_digest(text), new_digest,
                         'A seed file has the bytes its edge pins: ' + file)
        for old, new, _ in spec['recasts']:
            hits += text.count(new)
            text = text.replace(new, old)
        text, values = seed_values_put_back(case, spec, file, text)
        hits += values
        case.assertGreater(hits, 0, 'A named seed file holds a phrase of its edge: ' + file)
        case.assertEqual(hashlib.sha256(text.encode('utf-8')).hexdigest(), old_digest,
                         'A seed file is its predecessor with the named phrases replaced: ' + file)
        counts[file] = hits
    return counts


def seed_files_chain(case, specs, root=ROOT):
    """Hold the seed files of one event to every edge that names them, newest first.

    specs are the edges of the event, oldest first. A file has the digest its
    newest edge pins. With the phrases of that edge put back it has the digest
    that edge gives for the file before, and the next older edge that names
    the file has to pin that same digest. A phrase with a count of 0 stands in
    no string of the dossier, so it has to stand in a seed file its edge names,
    as the file was when that edge was reviewed. A value an edge names for a
    seed file goes back with its phrases. Where a dossier began to list
    its own entry of the configuration file, that entry has to stand in the
    retained copy of the whole file, and a later edge that names the entry has
    to begin from it. Returns, for each edge that names seed files, how often
    each of its files held a new phrase or a named value.
    """
    texts, counts = {}, {}
    for position in range(len(specs) - 1, -1, -1):
        spec = specs[position]
        for whole, whole_digest, part, part_digest in spec.get('input_parts', ()):
            retained = seed_text(whole, root)
            case.assertEqual(text_digest(retained), whole_digest,
                             'A seed file has the bytes its edge pins: ' + whole)
            case.assertEqual(text_digest(entry_text(retained, part.partition('#')[2])), part_digest,
                             'The entry a dossier begins to list stands in the retained file: ' + part)
            if part in texts:
                case.assertEqual(text_digest(texts[part]), part_digest,
                                 'A later edge begins from the entry an earlier one names: ' + part)
        case.assertLessEqual({name for name, *_ in spec.get('seed_values', ())},
                             {file for file, *_ in spec.get('seed_files', ())},
                             'A seed value belongs to a seed file its edge names')
        if not spec.get('seed_files'):
            continue
        held, counts[position] = {new: 0 for _, new, _ in spec['recasts']}, {}
        for file, old_digest, new_digest in spec['seed_files']:
            if file not in texts:
                texts[file] = seed_text(file, root)
            text, hits = texts[file], 0
            case.assertEqual(hashlib.sha256(text.encode('utf-8')).hexdigest(), new_digest,
                             'A seed file has the bytes its edge pins: ' + file)
            for old, new, _ in spec['recasts']:
                found = text.count(new)
                hits, held[new] = hits + found, held[new] + found
                text = text.replace(new, old)
            text, values = seed_values_put_back(case, spec, file, text)
            hits += values
            case.assertGreater(hits, 0, 'A named seed file holds a phrase of its edge: ' + file)
            case.assertEqual(hashlib.sha256(text.encode('utf-8')).hexdigest(), old_digest,
                             'A seed file is its predecessor with the named phrases replaced: ' + file)
            texts[file], counts[position][file] = text, hits
        for _, new, count in spec['recasts']:
            if not count:
                case.assertGreater(held[new], 0,
                                   'A phrase the dossier does not hold stands in a seed file of its edge: ' + new)
    return counts


def _recast_edge(case, current, spec, root, index_entry):
    """Validate the exact recast edge and return (its predecessor, the index entry it retained)."""
    event = current['id']
    previous = _bound(case, root, spec['previous_file'], spec['previous_wire'], spec['previous'])
    frozen = _bound(case, root, spec['current_file'], spec['current_wire'], spec['current'])
    case.assertEqual(current, frozen, 'Only the exact reviewed continuation changes are admitted')
    case.assertEqual(canonical(current), spec['current'], 'Only the exact reviewed continuation types are admitted')
    paths, new_review = explain_recast(case, spec, previous, frozen)

    if index_entry is None:
        index = json.loads((root / 'web/archive/index.json').read_bytes())
        entries = [row for row in index['events'] if row['id'] == event]
        case.assertEqual(len(entries), 1)
        index_entry = entries[0]
    entry = index_entry
    case.assertEqual(canonical(entry), spec['current_index_sha256'], 'Exact current recast index entry')
    case.assertEqual((entry['file'], entry['file_sha256'], entry['dossier_sha256'], entry['history_file']),
                     (spec['current_file'], spec['current_wire'], spec['current'], spec['history_file']))
    old_history = _bound(case, root, spec['previous_history_file'], spec['previous_history_wire'])
    history = _bound(case, root, spec['history_file'], spec['history_wire'])
    case.assertEqual(old_history['current_dossier_sha256'], spec['previous'])
    expected = copy.deepcopy(old_history)
    expected['current_dossier_sha256'] = spec['current']
    edge = {'dossier_sha256': spec['current'], 'file_sha256': spec['current_wire'],
            'file': spec['current_file'], 'review': new_review, 'predecessor_available': True,
            'changes': recast_history_changes(previous, paths)}
    expected['versions'] = [edge] + sorted(old_history['versions'], key=lambda row: row['dossier_sha256'])
    case.assertEqual(history, expected, 'Only the named recast edge may extend the retained history')
    retained = {**entry, 'file': spec['previous_file'], 'file_sha256': spec['previous_wire'],
                'dossier_sha256': spec['previous'], 'history_file': spec['previous_history_file']}
    # The index entry carries the creator rows, and a recast may reword an attribution basis there.
    for field in ('title', 'summary', 'coverage', 'creators'):
        retained[field] = copy.deepcopy(previous[field])
    case.assertEqual(canonical(retained), spec['previous_index_sha256'], 'Exact retained recast index entry')
    return copy.deepcopy(previous), retained


def recast_chain(case, current, root=ROOT, index_entry=None):
    """Return every (document, index entry) from the current version back through each recast edge.

    The first pair is the current document with the entry supplied. Each later
    pair is what one more edge retained, newest edge first, and each older edge
    reads the index entry the newer one retained.
    """
    chain = [(copy.deepcopy(current), index_entry)]
    for spec in reversed(RECAST_PROMOTIONS.get(current['id'], ())):
        chain.append(_recast_edge(case, chain[-1][0], spec, root, chain[-1][1]))
    return chain


def recast_boundary(case, current, root=ROOT, index_entry=None):
    """Return (retained document, retained index entry) after exact validation of every recast edge.

    Events without a recast edge come back unchanged with the entry supplied.
    These are the newest edges of their dossier, so they are peeled before every other.
    """
    return recast_chain(case, current, root, index_entry)[-1]


def recast_predecessor(case, current, root=ROOT):
    return recast_boundary(case, current, root)[0]


# The fields of a row that no edge reaches, apart from the notes an edge names under a time, a place or a
# transformation record.
ROW_HELD = ('id', 'name', 'source_id', 'url', 'href', 'kind', 'parent', 'status', 'time', 'place', 'roles',
            'transformation')


def held_notes_put_back(doc, specs=None):
    """A copy of doc with each note its recast edges name under a held key in the words it had before them.

    Only a string at a place an edge names in held_notes is touched, and only
    by the phrases of that edge, newest edge first. Everything else under a
    time, a place or a transformation record comes back as doc has it, so a
    comparison with an older version still fails on any other change there.
    Without specs every edge of the event is undone, which suits the newest
    dossier. A version in the middle of the chain passes the edges to undo.
    A note an edge moved out of a reported value goes back into that value,
    and the basis note beside it loses the moved sentence again. A place an edge
    corrected takes the value it had, in the same way.
    """
    def walk(value, path, patterns, pairs):
        if isinstance(value, dict):
            return {key: walk(item, path + (key,), patterns, pairs) for key, item in value.items()}
        if isinstance(value, list):
            return [walk(item, path + (index,), patterns, pairs) for index, item in enumerate(value)]
        if isinstance(value, str) and admitted_path(path, patterns):
            for old, new, _ in pairs:
                value = value.replace(new, old)
        return value
    restored = copy.deepcopy(doc)
    for spec in reversed(RECAST_PROMOTIONS.get(doc['id'], ()) if specs is None else specs):
        for kind, identity, value, now, basis, sentence in spec.get('corrected_places', ()):
            for row in restored[kind]:
                if row['id'] == identity and (row['place']['reported'], row['place']['basis']) == (
                        now, moved_note_basis(basis, sentence)):
                    row['place'].update(reported=value, basis=basis)
        for at, value, note, basis, sentence, _ in spec.get('moved_notes', ()):
            kept = None if basis is None else recast(basis, spec['recasts'])
            for _, item in objects_at(restored, at):
                if isinstance(item, dict) and (item.get('reported'), item.get('basis')) == (
                        value, moved_note_basis(kept, sentence)):
                    item['reported'] = value + note
                    if basis is None:
                        del item['basis']
                    else:
                        item['basis'] = kept
        if spec.get('held_notes'):
            restored = walk(restored, (), spec['held_notes'], spec['recasts'])
    return restored


def held_fields(row):
    """The fields of row that ROW_HELD lists.

    Compare them on rows of held_notes_put_back, so a note an edge names does
    not count as a difference.
    """
    return {name: row[name] for name in ROW_HELD if name in row}


def recast_index_entry(case, entry, root=ROOT):
    """A historical index view only. The real current index stays as it is."""
    specs = RECAST_PROMOTIONS.get(entry['id'])
    if not specs:
        return entry
    spec = specs[-1]
    current = _bound(case, root, spec['current_file'], spec['current_wire'], spec['current'])
    return recast_boundary(case, current, root, entry)[1]
