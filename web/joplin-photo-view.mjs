// Enhance source-linked photographs and radar figures with the shared viewer.
// Image links remain useful without JavaScript. No session data is retained.
import {mountPhotoViewer} from './photo-view.mjs';

const photoLinks = [...document.querySelectorAll('a[data-photo-id]')];
const links = new Map();
for (const link of photoLinks) if (!links.has(link.dataset.photoId)) links.set(link.dataset.photoId, link);
const dialog = document.getElementById('photo-dialog');
const openPhoto = mountPhotoViewer();
const rights = document.querySelector('#hospital-envelope a[href$="#page=4"]');
let currentId = null, ownedEntry = null, opener = null;
const entryOpeners = new Map();
let entrySequence = 0;

function selectedLink() {
  return links.get(new URL(location.href).searchParams.get('photo'));
}
function returnFocus() {
  const target = opener;
  if (!target) return;
  // History can restore user state after popstate dispatch.
  // Return focus on the next paint, unless another view opened meanwhile.
  requestAnimationFrame(() => {
    if (!dialog.open && currentId === null && opener === target && !selectedLink() &&
      document.visibilityState !== 'hidden') target.focus({preventScroll: true});
  });
}
function showFromLocation(preferred = null) {
  const selected = selectedLink();
  // Remember the actual article entry point for this document's owned history entry.
  // A reload has no owned predecessor and keeps the direct-link close behavior.
  const entryOpener = entryOpeners.get(history.state?.atlasJoplinPhotoEntry);
  const link = preferred instanceof Element && preferred.dataset.photoId === selected?.dataset.photoId ? preferred :
    entryOpener?.isConnected && entryOpener.dataset.photoId === selected?.dataset.photoId ? entryOpener : selected;
  if (!link) {
    currentId = null;
    if (dialog.open) dialog.close();
    returnFocus();
    return;
  }
  const figure = link.closest('figure');
  const image = link.querySelector('img');
  currentId = link.dataset.photoId;
  ownedEntry = entryOpener === link ? currentId : null;
  opener = link;
  if (link.dataset.photoKind === 'context-photograph') {
    openPhoto({
      title: link.dataset.photoTitle,
      asset: link.href,
      alt: image.alt,
      caption: figure.querySelector('figcaption').textContent,
      location: link.dataset.photoLocation,
      credit: link.dataset.photoCredit,
      source: link.dataset.photoSource,
      license: link.dataset.photoLicense,
      licenseUrl: link.dataset.photoRights,
    });
    document.getElementById('photo-source').textContent =
      link.dataset.photoSourceLabel || 'Inspect the original file, credit and reuse record';
    document.getElementById('photo-original').textContent =
      link.dataset.photoOriginalLabel || 'Open the unchanged original photograph';
    return;
  }
  const source = figure.querySelector('figcaption a[href*="#page="]');
  const annotated = link.dataset.photoKind === 'annotated-figure';
  const radar = link.dataset.photoKind === 'radar-figure';
  const itemRights = figure.closest('.documentary-note').querySelector('a[href$="#page=4"]');
  openPhoto({
    title: link.getAttribute('aria-label').replace(/^Open the /, ''),
    asset: link.href,
    alt: image.alt,
    caption: figure.querySelector('figcaption').textContent,
    location: radar ? 'The figure retains seven UTC radar labels as the source reports them. It does not establish a camera position, the wind at street level or the appearance of the tornado at a given time.' :
      'Camera capture time and position have not been established. No historical clock or viewpoint is assigned.',
    credit: radar ? 'NOAA radar images, enhanced by NIST. Complete report figure, annotations, source credit and original caption retained as a PNG derivative. No government endorsement is implied.' :
      annotated ? 'National Institute of Standards and Technology. Complete photograph rectangle and NIST annotation from the report, retained as a PNG derivative. No separate holder is credited for this figure. No endorsement is implied.' :
      'National Institute of Standards and Technology. Complete embedded report photograph, with no separate holder credited for this figure. No endorsement is implied.',
    source: source.href,
    license: "Read the report's own rights statement",
    licenseUrl: (itemRights || rights).href,
  });
  document.getElementById('photo-source').textContent = 'Complete source figure and caption';
  document.getElementById('photo-original').textContent = radar ? 'Open the complete radar figure and caption' : annotated ?
    'Open the complete photograph and NIST annotation' : 'Open the complete embedded photograph';
}
for (const link of photoLinks) {
  const id = link.dataset.photoId;
  link.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey ||
      event.shiftKey || event.altKey) return;
    event.preventDefault();
    const url = new URL(location.href);
    url.searchParams.set('photo', id);
    const entry = ++entrySequence;
    entryOpeners.set(entry, link);
    history.pushState({atlasJoplinPhotoEntry: entry}, '', url);
    showFromLocation(link);
  });
}
dialog.addEventListener('close', () => {
  // The shared viewer also receives queued close events after another image opens.
  if (dialog.open || currentId === null) return;
  if (selectedLink()?.dataset.photoId !== currentId) {
    currentId = null;
    returnFocus();
    return;
  }
  if (ownedEntry === currentId) {
    // Consume this close before the asynchronous history traversal.
    currentId = null;
    history.back();
  } else {
    // A direct image-view link has no viewer-owned predecessor to navigate to.
    const url = new URL(location.href);
    url.searchParams.delete('photo');
    history.replaceState(null, '', url);
    showFromLocation();
  }
});
window.addEventListener('popstate', showFromLocation);
showFromLocation();
document.body.dataset.photoViewer = 'ready';
