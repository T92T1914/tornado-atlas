"""A visitor view of existing reviewed packages and evidence references."""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlencode

from .archive import digest, dossiers
from .event_package import build_event_packages, fields, replay_inputs, reviewed_index, utc

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {
    'documentary': 'Documentary records',
    'chronology': 'Historical chronology',
    'geography': 'Geography',
    'footage': 'Recorded video',
    'appearance': 'Historical appearance',
    'radar': 'Radar context',
    'damage': 'Survey and damage evidence',
    'gaps': 'Gaps and source disagreements',
}
STATUS_TEXT = {
    'source_reported': 'Source-reported account', 'observed_sample': 'Inspected sample recorded',
    'disputed': 'Source disagreement', 'not_researched': 'Not researched',
    'source_label': 'Source time or date label', 'discrete_anchor': 'Discrete time anchor',
    'unregistered': 'Not established', 'links_only': 'Source links only',
    'permitted_hosting': 'Hosting basis recorded', 'unknown': 'Unknown reuse status',
    'restricted': 'Restricted reuse', 'reviewed_available': 'Reviewed record linked',
    'unavailable': 'Unavailable', 'documented_no_result': 'Documented search without a result',
    'not_applicable': 'Not applicable', 'published': 'Published record', 'candidate': 'Research lead',
}


def status_label(item, key):
    """Name the missing tie when a record prints an event association, a capture time, a video position or a place."""
    value = item['status'][key]
    if key == 'spatial' and value == 'source_reported':
        return 'Source-reported location'
    if key == 'spatial':
        value = 'unregistered'
    if value == 'unregistered':
        if key == 'temporal' and any(item['time'][role] is not None for role in ('event', 'capture', 'video')):
            return 'Tie to the event clock not established'
        if key == 'spatial' and item['place']['reported'] is not None:
            return 'Tie to the map not established'
    return STATUS_TEXT[value]


def layer_references(root, doc):
    path = root / 'exhibits' / doc['id'] / 'layers.json'
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding='utf-8'))
    fields(data, ('schema_version', 'event_id', 'dossier_sha256', 'survey', 'layers'), 'evidence layer references')
    if type(data['schema_version']) is not int or data['schema_version'] != 1 or data['event_id'] != doc['id']:
        raise ValueError('Evidence layer references belong to a different event')
    if data['dossier_sha256'] != digest(doc):
        raise ValueError('Evidence layer references need review against the changed dossier')
    if data['survey'] is not None:
        fields(data['survey'], ('sha256', 'basis'), 'reviewed survey coverage')
        if not isinstance(data['survey']['basis'], str) or not data['survey']['basis'].strip():
            raise ValueError('Survey coverage needs its reviewed basis')
        if not isinstance(data['survey']['sha256'], str) or not re.fullmatch('[0-9a-f]{64}',data['survey']['sha256']):
            raise ValueError('Survey coverage needs an exact reviewed digest')
    fields(data['layers'], ('geography', 'damage', 'appearance', 'gaps'), 'context layer references')
    for layer in data['layers'].values():
        fields(layer, ('basis', 'observations', 'media'), 'layer membership')
        if not isinstance(layer['basis'], str) or not layer['basis'].strip():
            raise ValueError('Layer membership needs its reviewed classification basis')
        for kind in ('observations', 'media'):
            ids = layer[kind]
            if not isinstance(ids, list) or any(not isinstance(i, str) for i in ids) or len(set(ids)) != len(ids):
                raise ValueError('Layer references must be distinct evidence identifiers')
            if set(ids) - {item['id'] for item in doc[kind]}:
                raise ValueError('Layer reference is absent from its own event dossier')
    return {**data['layers'], 'survey':data['survey']}


def reviewed(items):
    return [item for item in items if item['status']['intake'] == 'published'
            and item['status']['availability'] == 'reviewed_available'
            and item['status']['assertion'] != 'not_researched']


def published_disputes(items):
    """Keep a qualified disagreement visible without admitting it to other layers."""
    return [item for item in items if item['status']['intake'] == 'published'
            and item['status']['assertion'] == 'disputed'
            and item['status']['availability'] in ('reviewed_available', 'disputed')]


def validate_source_comparison_joins(doc, timeline):
    """Join declared photo context to its reviewed documentary point record."""
    sources = {row['id']: row for row in doc['sources']}
    media = {row['id']: row for row in doc['media']}
    used = set()
    for sequence in timeline.get('photo_sequences', []):
        for sample in sequence['samples']:
            comparison = sample.get('source_comparison')
            if comparison is None:
                continue
            source = sources.get(comparison['source_id'])
            point = media.get(comparison['record_id'])
            if (source is None or point is None or point['id'] in used
                    or source['url'] != comparison['url']
                    or source['revision'] != comparison['version_identity']
                    or point['source_id'] != source['id']
                    or point['url'] != comparison['url'] or point['kind'] != 'video'
                    or point['parent'] is not None
                    or point['status']['intake'] != 'published'
                    or point['status']['availability'] != 'reviewed_available'
                    or point['status']['assertion'] != 'observed_sample'
                    or point['status']['temporal'] != 'source_label'
                    or point['status']['spatial'] != 'unregistered'
                    or point['status']['rights'] != 'links_only'
                    or point['time']['alignment'] is not None
                    or point['place']['coordinates'] is not None
                    or not isinstance(point['review'], dict)
                    or point['review'].get('photo_sample_id') != sample['id']
                    or point['review'].get('photo_reported_utc') != sample['reported_utc']
                    or digest(point['review'].get('source_comparison')) != digest(comparison)
                    or point['time']['video'] != {'start_seconds': comparison['requested_seconds'],
                                                 'end_seconds': comparison['requested_seconds']}
                    or point['time']['capture'] != {'reported': comparison['printed_utc'],
                                                   'precision': comparison['reading_precision']}):
                raise ValueError('Photo source comparison differs from its reviewed documentary point')
            used.add(point['id'])


def validate_hosted_photo_joins(doc, timeline, web=None):
    """Require each full copy's own reviewed item grant and exact source identity.

    These declarations cannot authenticate permission. Their source review is
    separate; neither the article nor a sibling item inherits a hosting grant.
    """
    import hashlib
    media = {row['id']: row for row in doc['media']}
    sources = {row['id']: row for row in doc['sources']}
    used = set()
    for sequence in timeline.get('photo_sequences', []):
        for sample in sequence['samples']:
            image = sample.get('hosted_image')
            if image is None:
                continue
            from .event_package import _validate_hosted_photo
            _validate_hosted_photo(image, sample)
            point = media.get(image['record_id'])
            source = sources.get(image['source_id'])
            if (point is None or source is None or point['id'] in used
                    or point['source_id'] != source['id'] or point['url'] != image['original_url']
                    or point['kind'] != 'photograph' or point['parent'] is not None
                    or point['status'] != dict(intake='published', assertion='observed_sample',
                        temporal='source_label', spatial='unregistered', availability='reviewed_available', rights='permitted_hosting')
                    or point['time']['alignment'] is not None or point['time']['video'] is not None
                    or point['place']['coordinates'] is not None
                    or point['time']['capture'] != {'reported':sample['reported_utc'], 'precision':'creator_reported_second_unquantified'}
                    or not isinstance(point['review'], dict)
                    or point['review'].get('photo_sample_id') != sample['id']
                    or digest(point['review'].get('hosted_image')) != digest(image)
                    or point['review'].get('permission') != dict(item_url=image['original_url'],
                        use='unchanged_documentary_display', credit=image['creator'], preserve_marks=True,
                        basis=image['rights_basis'])
                    or point['transformation'] != dict(recipe='Unchanged full published JPEG; complete location, time and copyright marks retained.',
                        **{k:image[k] for k in ('asset','sha256','bytes','width','height','alt')}, source_sha256=image['sha256'])):
                raise ValueError('Hosted photograph differs from its own reviewed item permission or identity')
            creator = next((row for row in doc['creators'] if row['id'] == point['roles']['creator']), None)
            if (creator is None or creator['name'] != image['creator']
                    or point['roles']['rights_holder'] != creator['id']):
                raise ValueError('Hosted photograph differs from its credited creator and rights holder')
            used.add(point['id'])
            if web is not None:
                path = web / image['asset']
                if (path.is_symlink() or not path.resolve().is_relative_to(web.resolve())
                        or not path.is_file() or path.stat().st_size != image['bytes']):
                    raise ValueError('Hosted full photograph is missing or has different bytes')
                raw = path.read_bytes()
                if hashlib.sha256(raw).hexdigest() != image['sha256']:
                    raise ValueError('Hosted full photograph fingerprint differs')


def replay_only_row(event, packages):
    """Coverage of an indexed event that has a survey time replay and no dossier.

    Each layer a dossier would supply is stated as not linked. Nothing is taken
    from another event. An event without a dossier is refused unless its replay
    is a version 3 or a version 4 package. A version 4 package holds radar
    points, so its radar layer has the state context. The label says what the
    points are, and the text says what they are not.
    """
    config = packages.get(event['replay']) if event['replay'] else None
    if config is None or config.get('schema_version') not in (3, 4):
        raise ValueError('Coverage requires the selected event dossier, without borrowing another event')
    bundle = json.loads(packages[config['bundle']])
    printed = bundle['anchor_rows']['rows']
    pinned = sum(row['along_m'] is not None for row in printed)
    conflicts = sum(note['kind'] == 'source_conflict' for note in bundle['clock_notes']['notes'])
    replay = 'reconstruction.html?'+urlencode({'event':event['id']})
    layers = {}
    def add(identifier, state, label, basis, routes=()):
        layers[identifier] = {'id':identifier, 'title':LAYERS[identifier], 'state':state,
                              'label':label, 'basis':basis, 'items':[], 'routes':list(routes)}
    add('documentary', 'not_linked', 'No evidence dossier published',
        'This event has a page that lists the printed times of its replay and their sources. '
        'No evidence dossier is published for it, so no reviewed source card, observation or media record is linked here.',
        routes=[('Read the page of printed times', event['documentary'])])
    add('chronology', 'geographic_clock', 'Printed survey times', config['clock']['basis'],
        routes=[('Open the replay of printed times', replay)])
    add('geography', 'replay', 'Geographic replay on survey time anchors',
        f'{pinned} of {len(printed)} printed rows are pinned to a midline that Tornado Atlas computes from the published '
        'damage outline. Each pinned position is an estimate. Between two pinned rows the marker is interpolated along the '
        'midline at one speed, and no source gives a position between printed times.',
        routes=[('Inspect the replay and its sources', replay)])
    add('damage', 'not_classified', 'No reviewed layer reference linked',
        'The replay draws the published damage outline. No survey record and no damage photograph is linked for this event.')
    add('footage', 'not_linked', 'No reviewed video linked', 'No recording of this event is linked here.')
    add('appearance', 'not_admitted', 'No historical interval admitted',
        'The package registers no appearance interval, no funnel, no width and no wind.')
    radar_state, radar_label, radar_routes = 'not_linked', 'No reviewed radar linked', []
    radar = 'The package holds no radar frame.'
    if config['schema_version'] == 4:
        track = bundle['radar_track']
        points = [feature['properties']['utc'] for feature in bundle['geometry']['features']
                  if feature['properties']['role'] == 'radar_couplet_center']
        inside = sum(config['clock']['start_utc'] <= utc <= config['clock']['end_utc'] for utc in points)
        radar += (f' It holds {len(points)} radar points that a rule of the museum places from {len(track["entries"])} archived volumes of the '
                  f'radar {track["radar"]["id"]}. Each is the middle of a velocity signature in one sweep, at the height of the beam there. '
                  f'It is not a position of the tornado. The replay lists every point and draws the {inside} whose sweeps lie inside its clock.')
        radar_state, radar_label = 'context', 'Radar points of the parent circulation, placed by a rule of the museum'
        radar_routes = [('Read the result of every volume', event['documentary']+'#radar-volumes')]
    add('radar', radar_state, radar_label, radar, routes=radar_routes)
    add('gaps', 'disputed' if conflicts else 'unknown',
        'Source disagreements and missing layers' if conflicts else 'Source limits and missing layers',
        'A missing reviewed layer is a limit of this publication. It does not establish that a historical source does not exist. '
        f'The replay shows {conflicts} quantities on which its sources differ, each value with the place that prints it.',
        routes=[('Read where the sources differ', event['documentary']+'#source-differences')])
    return {'event':event, 'doc':None, 'dossier_sha256':None, 'layers':layers}


def coverage_rows(root=ROOT):
    index = reviewed_index(root)
    packages = build_event_packages(root, replay_inputs(root))
    docs = {doc['id']: doc for doc in dossiers(root)}
    rows = []
    for event in index['events']:
        doc = docs.get(event['id'])
        if doc is None:
            rows.append(replay_only_row(event, packages))
            continue
        config = packages.get(event['replay']) if event['replay'] else None
        if config and config.get('schema_version') in (3, 4):
            # The rows below describe published minute positions. A survey time replay has none.
            raise ValueError('Coverage of a survey time replay beside a dossier is not written')
        refs = layer_references(root, doc)
        media = reviewed(doc['media'])
        bundle = json.loads(packages[config['bundle']]) if config else None
        if bundle:
            validate_source_comparison_joins(doc, bundle.get('appearance_timeline', {}))
            validate_hosted_photo_joins(doc, bundle.get('appearance_timeline', {}), root / 'web')
        chronology = packages.get(event.get('chronology'))
        static_survey = None
        if doc['id'] == 'tuscaloosa-birmingham-2011' and refs and refs['survey'] is not None:
            from .tuscaloosa_survey import load_survey
            static_survey = load_survey(root)
        layers = {}
        def add(identifier, state, label, basis, *, items=None, routes=None):
            layers[identifier] = {'id':identifier, 'title':LAYERS[identifier], 'state':state,
                                  'label':label, 'basis':basis, 'items':items or [], 'routes':routes or []}
        add('documentary', 'context' if doc['sources'] else 'not_linked',
            'Reviewed source records' if doc['sources'] else 'No reviewed source card linked',
            'Read the selected documentary accounts, original sources and inspection limits.' if doc['sources'] else
            'The documentary route is available. No reviewed source card is linked in this dossier.',
            routes=[('Read documentary chapter',event['documentary']),
                    ('Read this dossier version','dossier.html?'+urlencode({'event':event['id'],'revision':digest(doc)}))])
        if chronology:
            add('chronology', 'documentary', 'Documentary chronology', chronology['clock']['basis'],
                routes=[('Open documentary chronology','reconstruction.html?'+urlencode({'event':event['id']}))])
        elif config:
            add('chronology', 'geographic_clock', 'Published position clock', config['clock']['basis'],
                routes=[('Open geographic replay','reconstruction.html?'+urlencode({'event':event['id']}))])
        else:
            add('chronology','not_admitted','No interactive chronology admitted',
                'Reported or disputed time labels may be linked in the dossier. They do not supply an admitted interactive clock.')
        for identifier in ('geography','damage'):
            selected = []
            if refs:
                for kind in ('observations','media'):
                    selected.extend((kind, item) for item in reviewed(doc[kind]) if item['id'] in refs[identifier][kind])
            if identifier == 'geography' and config:
                add(identifier,'replay','Geographic replay',
                    'Published minute positions with linear longitude/latitude interpolation between them. The orbiting viewpoint and map symbol are illustrative.',
                    items=selected,routes=[('Inspect replay and its source','reconstruction.html?'+urlencode({'event':event['id']}))])
            elif identifier == 'damage' and refs and refs['survey'] is not None:
                survey = static_survey if static_survey is not None else (bundle or {}).get('survey')
                if not survey or digest(survey) != refs['survey']['sha256'] or not survey.get('points'):
                    raise ValueError('Mapped survey coverage differs from its reviewed event reference')
                if static_survey is not None:
                    add(identifier,'survey','Estimated footprint and untimed survey accounts',survey['limits']+' '+refs['survey']['basis'],
                        items=selected,routes=[('Explore the NWS survey accounts','tuscaloosa.html#damage-map'),
                            ('Read an original survey account','tuscaloosa.html?'+urlencode({'account':survey['points'][0]['id']})+'#survey-account-0')])
                else:
                    add(identifier,'survey','Mapped, untimed survey outcomes',survey['time_note']+' '+refs['survey']['basis'],
                        items=selected,routes=[('Inspect surveyed outcomes','reconstruction.html?'+urlencode({'event':event['id'],'survey':survey['points'][0]['id']}))])
            else:
                add(identifier,'context' if selected else 'not_classified',
                    'Source context, without geographic replay' if selected and identifier == 'geography' else
                    'Reported outcomes and documentary context' if selected else 'No reviewed layer reference linked',
                    refs[identifier]['basis'] if refs else 'This dossier has no reviewed layer classification in this publication.',items=selected)
        videos = [('media', item) for item in media if item['kind'] == 'video']
        anchored = [(kind, item) for kind, item in videos
                    if item['status']['temporal'] == 'discrete_anchor']
        context = [(kind, item) for kind, item in videos
                   if item['status']['temporal'] != 'discrete_anchor']
        samples = bool(anchored)
        mixed = bool(anchored and context)
        video_basis = 'Each linked recording keeps its inspection scope, edit identity and clock basis. Discrete samples do not establish a continuously inspected interval.'
        if mixed:
            video_basis = (f'{len(anchored)} linked video records retain discrete time anchors. '
                           f'{len(context)} additional video record'+('s supply' if len(context) != 1 else ' supplies')+
                           ' documentary context without a discrete historical anchor. '
                           'A record without an established time or place does not inherit another recording’s timing, viewpoint or appearance coverage. '+video_basis)
        add('footage','samples' if samples else 'context' if videos else 'not_linked',
            'Discrete video samples and separate documentary context' if mixed else
            'Discrete video samples' if samples else 'Recorded video context' if videos else 'No reviewed video linked',
            video_basis,items=videos)
        timeline = (bundle or {}).get('appearance_timeline',{})
        registered = [window for window in timeline.get('windows',[]) if window['kind'] == 'registered']
        photos = timeline.get('photo_sequences',[])
        if registered and doc['reconstruction']['appearance'] == 'unregistered':
            raise ValueError('Appearance registration and dossier coverage disagree; review before publication')
        visual = []
        if refs:
            for kind in ('observations','media'):
                visual.extend((kind,item) for item in reviewed(doc[kind]) if item['id'] in refs['appearance'][kind])
        add('appearance','registered' if registered else 'not_admitted',
            'Intervals with a reviewed time and viewpoint' if registered else 'No historical interval admitted',
            ('Each appearance interval keeps its published source and the basis of its time and viewpoint. ' if registered else
             'No appearance interval with a reviewed historical time and a reviewed viewpoint is admitted in this event package. ')+
            (refs['appearance']['basis'] if refs else 'No reviewed visual-context classification is linked here.'),items=visual)
        if photos:
            appearance = layers['appearance']
            count = sum(len(sequence['samples']) for sequence in photos)
            partial_count = sum(sample.get('partial_form') is not None
                                for sequence in photos for sample in sequence['samples'])
            appearance.update({
                'state': 'registered' if registered else 'photo_samples',
                'label': 'Video intervals with a reviewed time and viewpoint, and separate photo instants' if registered else
                         'Separately declared inspected photo instants',
                'basis': appearance['basis']+
                         f' {count} separately declared inspected photo instants in {len(photos)} sparse sequences. '+
                         'The sample span has no continuous coverage, and one photograph has no duration. '+
                         'No photo is held or interpolated. Schema validation does not repeat inspection, '+
                         'authenticate sources or grant reuse permission. Photo declarations do not change '+
                         "the dossier's appearance classification.",
                'registered_interval_count': len(registered),
                'photo_sample_count': count,
                'photo_sequence_count': len(photos),
            })
            if partial_count:
                forms = [sample['partial_form'] for sequence in photos for sample in sequence['samples'] if sample.get('partial_form')]
                margin_count = sum(form['kind'] == 'visible_margin' for form in forms)
                condensation_count = sum(form['kind'] == 'visible_condensation_region' for form in forms)
                appearance['partial_form_sample_count'] = partial_count
                if condensation_count:
                    appearance['partial_margin_sample_count'] = margin_count
                    appearance['partial_condensation_sample_count'] = condensation_count
                    appearance['label'] = 'Sparse photo instants and independently authored partial forms'
                    appearance['basis'] += (f' {margin_count} samples include open-margin interpretations and '
                                            f'{condensation_count} include a filled partial-condensation interpretation. '
                                            'A closed support polygon is a display container, not a complete optical silhouette. '
                                            'Physical shape, extent and numeric camera fields remain null. Each form has no '
                                            'duration and leaves every unsampled instant unknown.')
                else:
                    appearance['label'] = 'Sparse photo instants and independently authored partial margins'
                    appearance['basis'] += (f' {partial_count} samples include a separately admitted source-linked '
                                            'coarse open-margin interpretation. Physical shape, extent and numeric '
                                            'camera fields remain null. These forms have no duration and leave '
                                            'every unsampled instant unknown. They are not continuous video intervals.')
            photo_sources = {source['id']:source for source in timeline['photo_sources']}
            def photo_url(sequence, sample):
                seconds = int((utc(sample['reported_utc'])-utc(config['clock']['start_utc'])).total_seconds())
                return 'reconstruction.html?'+urlencode({
                    'event':event['id'], 't':seconds, 'appearance_view':'photo',
                    'appearance_photo':sequence['id'],
                })
            appearance['photo_sequences'] = [{
                'id':sequence['id'], 'basis':sequence['basis'],
                'player_url':photo_url(sequence, sequence['samples'][0]),
                'samples':[{
                    **sample, 'source':photo_sources[sample['source_id']],
                    'player_url':photo_url(sequence, sample),
                } for sample in sequence['samples']],
            } for sequence in photos]
        radar = [('media', item) for item in media if item['kind'] == 'radar']
        add('radar','context' if radar else 'not_linked','Source radar context' if radar else 'No reviewed radar linked',
            'Source radar images and their clocks remain separate from optical appearance, ground-level wind and surveyed outcomes.',items=radar)
        disputed = [('observations', item) for item in published_disputes(doc['observations'])]
        uncertainties = list(disputed)
        if refs:
            for kind in ('observations','media'):
                for item in reviewed(doc[kind]):
                    if item['id'] in refs['gaps'][kind] and not any(k == kind and existing['id'] == item['id'] for k,existing in uncertainties):
                        uncertainties.append((kind,item))
        add('gaps','disputed' if disputed else 'unknown',
            'Source disagreements and missing layers' if disputed else 'Source limits and missing layers',
            'A missing reviewed layer is a limit of this publication. It does not establish that a historical source does not exist. '+
            (refs['gaps']['basis'] if refs else 'Inspect the pinned dossier for its recorded limits.'),items=uncertainties,
            routes=[('Inspect all limits in this dossier version','dossier.html?'+urlencode({'event':event['id'],'revision':digest(doc)}))])
        rows.append({'event':event, 'doc':doc, 'dossier_sha256':digest(doc), 'layers':layers})
    return rows


def recorded_value(value):
    """Render existing clock and inspection fields without deriving a value."""
    if value is None:
        return 'Not established in this record.'
    if isinstance(value, dict):
        return '<dl>'+''.join('<dt>'+html.escape(key.replace('_',' ').capitalize())+'</dt><dd>'+recorded_value(child)+'</dd>' for key,child in value.items())+'</dl>'
    if isinstance(value, list):
        return '<ul>'+''.join('<li>'+recorded_value(child)+'</li>' for child in value)+'</ul>'
    return html.escape(str(value))


def render_page(rows, root=ROOT):
    from .museum_navigation import navigation
    esc = html.escape
    output = ['<!doctype html><html lang="en" data-appearance="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
              '<title>Tornado Atlas | Evidence coverage</title><link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="appearance.css"><link rel="stylesheet" href="coverage.css"><script src="appearance.js"></script><script type="module" src="coverage-view.mjs"></script><link rel="stylesheet" href="museum.css"></head>',
              '<body><a class="skip" href="#coverage-content">Skip to coverage</a><header><a class="brand" href="atlas.html">TORNADO ATLAS</a>',
              '<div class="reading-appearance"><label for="reading-appearance">Appearance</label><select id="reading-appearance" disabled><option value="dark" selected>Obscur</option><option value="light">Clair</option><option value="system">Auto</option></select><small id="reading-appearance-help">Changing appearance requires JavaScript.</small></div>',
              '<!-- museum-navigation -->'+navigation(root, 'coverage')+'<!-- /museum-navigation --></header>',
              '<main id="coverage-content" tabindex="-1" class="coverage-main"><h1>Evidence coverage</h1><p>Find the published evidence and the limits of each reconstruction layer.</p><p>This compares selected reviewed records. A missing layer means no reviewed item is linked for it here. Historical sources may exist elsewhere.</p><p>Inspection and rights statements are retained from the reviewed dossiers. Generating this coverage does not repeat source inspection.</p>',
              '<form id="coverage-filters" method="get" aria-label="Filter evidence coverage"><label for="coverage-event">Event</label><select name="event" id="coverage-event"><option value="">All published events</option>']
    for row in rows:
        output.append(f'<option value="{esc(row["event"]["id"])}">{esc(row["event"]["title"])}</option>')
    output.append('</select><label for="coverage-layer">Evidence layer</label><select name="layer" id="coverage-layer"><option value="">All layers</option>')
    for identifier, title in LAYERS.items():
        output.append(f'<option value="{identifier}">{title}</option>')
    output.extend(['</select><button type="submit">Show coverage</button><a href="coverage.html">Clear filters</a></form>',
                   '<noscript><p>All published coverage is available below. Filtering requires JavaScript. The documentary, dossier and original source links remain available.</p></noscript>',
                   '<p id="coverage-status" aria-live="polite"></p><p id="coverage-error" role="alert" hidden></p><div id="coverage-results">'])
    for row in rows:
        event, doc = row['event'], row['doc']
        source_by_id = {source['id']:source for source in doc['sources']} if doc else {}
        output.append(f'<article class="coverage-event" data-event="{esc(event["id"])}"><h2>{esc(event["title"])}</h2><p><a href="{esc(event["documentary"])}">{"Read documentary chapter" if doc else "Read the page of printed times"}</a></p>')
        for layer in row['layers'].values():
            output.append(f'<section class="coverage-layer" data-layer="{layer["id"]}" data-state="{layer["state"]}" aria-labelledby="{event["id"]}-{layer["id"]}"><h3 id="{event["id"]}-{layer["id"]}">{layer["title"]}</h3><p class="coverage-state">{esc(layer["label"])}</p><p>{esc(layer["basis"])}</p>')
            for label, href in layer['routes']:
                output.append(f'<p><a href="{esc(href)}">{esc(label)}</a></p>')
            for sequence in layer.get('photo_sequences',[]):
                output.append(f'<details class="coverage-photo-sequence"><summary>Separately declared photo sequence: {esc(sequence["id"])} ({len(sequence["samples"])} reported instants)</summary><p>{esc(sequence["basis"])}</p>')
                output.append('<p>Sparse reported instants only. A single still has no duration. Before, between and after samples, photographic appearance remains unknown. Inspection declarations are retained here, without repeated inspection or source authentication.</p>')
                output.append(f'<p><a href="{esc(sequence["player_url"])}">Open this sequence at its first reported photo instant</a></p><ul class="coverage-evidence">')
                for sample in sequence['samples']:
                    source = sample['source']
                    uncertainty = 'Unquantified.' if sample['timing']['uncertainty_seconds'] is None else f'±{sample["timing"]["uncertainty_seconds"]} seconds.'
                    output.append(f'<li><h4>{esc(sample["image"]["panel_locator"])}</h4><p>Source: {esc(source["title"])}. Creator: {esc(source["creator"])}. Publisher: {esc(source["publisher"])}.</p>')
                    output.append(f'<p>Publication identity: {esc(source["publication_identity"])}. Resource version: {esc(source["version_identity"])}. Original resource locator: {esc(source["original_locator"])}.</p>')
                    output.append(f'<p><a href="{esc(source["url"])}" target="_blank" rel="noopener">Open the original publication</a> · <a href="{esc(sample["image"]["original_url"])}" target="_blank" rel="noopener">Open the exact original image or panel</a></p>')
                    output.append(f'<p>Reported UTC label: {esc(sample["reported_utc"])}. Timing uncertainty: {esc(uncertainty)}</p><p><a href="{esc(sample["player_url"])}">Open this reported photo instant in the player</a></p>')
                    if sample.get('source_comparison'):
                        comparison = sample['source_comparison']
                        movie_url = comparison['url'] + '&t=' + str(int(comparison['requested_seconds'])) + 's'
                        output.append('<p>Checked movie context. Readable movie clock: ' + esc(comparison['printed_clock']) +
                                      ' UTC. The exact photographic exposure remains unknown. ' + esc(comparison['visibility_limits']) +
                                      '</p><p><a href="' + esc(movie_url) + '" target="_blank" rel="noopener">Open the original movie near this checked view</a></p>')
                    output.append('<div class="coverage-inspection">'+recorded_value({
                        'source_identity_basis':source['identity_basis'],
                        'resource_digest':source['sha256'],
                        'image_identity':sample['image'],
                        'source_reported_timing':sample['timing'],
                        'inspection_declaration':sample['inspection'],
                        'viewpoint':sample['viewpoint'],
                        'declared_visible_characteristics':sample['characteristics'],
                        'boundary_limits':sample['boundary_limits'],
                        'partial_form':sample.get('partial_form'),
                        'use_and_rights_basis':source['rights'],
                    })+'</div><p>Numeric pose and calibration are unestablished. Shape and extent are unassigned. These photo declarations supply no continuous appearance interval with a reviewed time and viewpoint.</p></li>')
                output.append('</ul></details>')
            if layer['items']:
                output.append(f'<details><summary>Inspect linked evidence ({len(layer["items"])})</summary><ul class="coverage-evidence">')
                for kind, item in layer['items']:
                    source = source_by_id[item['source_id']]
                    query = {'event':event['id'],'revision':row['dossier_sha256'],'media' if kind == 'media' else 'observation':item['id']}
                    href = 'dossier.html?'+urlencode(query)+'#'+('media-' if kind == 'media' else 'observation-')+item['id']
                    output.append(f'<li><h4><a href="{esc(href)}">{esc(item["title"])}</a></h4><p>{esc(item["account"])}</p><p class="coverage-limits">{esc(item["limits"])}</p>')
                    labels = ['Evidence: '+STATUS_TEXT[item['status']['assertion']],
                              'Time: '+status_label(item, 'temporal'),
                              'Place: '+status_label(item, 'spatial'),
                              'Reuse: '+STATUS_TEXT[item['status']['rights']]]
                    output.append('<p class="coverage-basis">'+' · '.join(esc(value) for value in labels)+'</p>')
                    output.append('<details><summary>Recorded time and date roles</summary><dl>')
                    for role,label in (('event','Event association'),('capture','Capture time or date'),('publication','Publication time or date'),('retrieval','Source retrieval'),('video','Video presentation bounds'),('alignment','Historical alignment')):
                        output.append('<dt>'+label+'</dt><dd>'+recorded_value(item['time'][role])+'</dd>')
                    output.append('</dl></details>')
                    output.append(f'<p>Source: <a href="{esc(source["url"])}">{esc(source["title"])}</a>. Locator: {esc(item["locator"])}</p><p>Recorded source revision: {esc(source["revision"])}</p><p>Inspection scope, retained from source card: {esc(source["access"])}</p><p>Item inspection record, retained from dossier:</p><div class="coverage-inspection">'+recorded_value(item['review'])+f'</div><p>Reuse record: {esc(source["rights"])}</p></li>')
                output.append('</ul></details>')
            output.append('</section>')
        output.append('</article>')
    output.append('</div></main><footer><p>Historical evidence, not current warnings. Replay, optical appearance, radar and damage retain separate evidence bases.</p><a href="dossier.html">Browse evidence dossiers</a></footer></body></html>')
    return ('\n'.join(output)+'\n').encode('utf-8')


def publication(root=ROOT):
    return {'coverage.html': render_page(coverage_rows(root), root)}


def build(root=ROOT):
    artifacts = publication(root)
    for relative, raw in artifacts.items():
        (root / 'web' / relative).write_bytes(raw)
    return {'published':list(artifacts)}


if __name__ == '__main__':
    print(json.dumps(build()))
