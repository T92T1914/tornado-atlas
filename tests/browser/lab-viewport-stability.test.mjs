import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fixture,base} from './harness.mjs';
import {spacedOnly} from './spacing-support.mjs';

// These literal published identities are independent of the viewport adapter.
// Full bytes, rights, marks, real drawing and paused tracer coordinates also
// retain their separate controls in laboratory-reading-evidence and wind-appearance.
const REFERENCES={
 'el-reno-2013':{file:'el-reno-2013-854b56dffaf8720e27be.json',media:'nolte-231037-full-documentary',asset:'assets/el-reno-2013/nolte-231037-full.jpg',width:1920,height:1080},
 'joplin-2011':{file:'joplin-2011-68dca24097277ba2afb7.json',media:'friskey-joplin-storm',asset:'assets/joplin-2011/storm.jpg',width:1557,height:932},
 'blackwell-1955':{file:'blackwell-1955-9e74182ea8d0076dae45.json',media:'nara-blackwell-aerial-aftermath',asset:'assets/blackwell-1955/nara-283884.jpg',width:3000,height:2371},
 'tuscaloosa-birmingham-2011':{file:'tuscaloosa-birmingham-2011-e0ed6012db7845157367.json',media:'oliveira-2019-tornado-video-frames',asset:'assets/tuscaloosa-birmingham-2011/tornado-video-frames-oliveira2019.png',width:1351,height:767},
 'moore-2013':{file:'moore-2013-d7a6ec9d4ca0081f368b.json',media:'moore-medical-center-survey',asset:'assets/moore-2013/IMG_9287-800.jpg',width:800,height:533},
 'udall-1955':{file:'udall-1955-33163d1731a0f30fae5e.json',media:'nws-blackwell-warning2',asset:'assets/blackwell-1955/nws-warning2.jpg',width:608,height:436},
};
// The four reviewed continuations retain these exact earlier reference items.
// Only their current immutable dossier filenames change. Holds remain exact URLs.
const REVIEWED_PUBLICATIONS={
  "el-reno-2013": {
    "file": "el-reno-2013-3a4374318d08b471b959.json",
    "wire": "fda8f908acffe9b264a19c3a6f1303dd709533138c20c97cdfee641e11503813",
    "previous_wire": "7033875ffc69f083f131ddfb31136afab6d5af418e4d0bb9dbfa3d69b5c5b131"
  },
  "joplin-2011": {
    "file": "joplin-2011-287b0f5e3036c9f76549.json",
    "wire": "9133b8b962c879c395a9125e78567d47dae2cd8c5f4b221b8da06ebbf0c52dc0",
    "previous_wire": "05d6966cb4c1e6469c1b1cae9ed26b0799f330ecfb696ab80efb2d11d2315bd2"
  },
  "blackwell-1955": {
    "file": "blackwell-1955-dcb7f27027e6e6192902.json",
    "wire": "d14d75d302f1236b507e7e583420ff9c6ac7a6c0ee2c7807efa37f3fd3a62cd5",
    "previous_wire": "7d4aad53d4bdaa7fd9813a5b4f962145bfe484fd0d0a0b9195128364b8232dd1"
  },
  "tuscaloosa-birmingham-2011": {
    "file": "tuscaloosa-birmingham-2011-22697c0e0b3bcdf5fce7.json",
    "wire": "fd8a0deb7a5dc0a7cf239a364dd46624b86a354e67a84cab110cf8bf1bcd353c",
    "previous_wire": "e97e0a32c9888a7dfc359ef8a1d954e0c092ea900d69d031e3c1464c1cc07f63"
  }
};
// Later spacing edges put back the spaces text extraction removed, two of them
// for Tuscaloosa. Their reference items may differ from the earlier ones by
// inserted spaces only.
const SPACED_PUBLICATIONS={
  "tuscaloosa-birmingham-2011": {
    "previous_file": "tuscaloosa-birmingham-2011-22697c0e0b3bcdf5fce7.json",
    "previous_wire": "fd8a0deb7a5dc0a7cf239a364dd46624b86a354e67a84cab110cf8bf1bcd353c",
    "file": "tuscaloosa-birmingham-2011-8f81c2eb355da5d9dc72.json",
    "wire": "22b204454d86d3b7891bc307aa5b90395278d893db4ac25f4aeb852798da0d5d"
  },
  "moore-2013": {
    "previous_file": "moore-2013-d7a6ec9d4ca0081f368b.json",
    "previous_wire": "1541685e18bc57b125e1779658c39c5858dc05e2e4bad71af193b06f2ae3145f",
    "file": "moore-2013-5c2ac0ec0006b1eee3e0.json",
    "wire": "b00333f3cc740e24dd9e8760e00f5ff640518b3ea543f4e7595ab42063c3965b"
  },
  "el-reno-2013": {
    "previous_file": "el-reno-2013-3a4374318d08b471b959.json",
    "previous_wire": "fda8f908acffe9b264a19c3a6f1303dd709533138c20c97cdfee641e11503813",
    "file": "el-reno-2013-be9fdcbfb14a0da6b850.json",
    "wire": "5b3c010a2440b44ed667108a4a8e986d82077eeebf49b3e459d97bc21019ae9a"
  },
  "joplin-2011": {
    "previous_file": "joplin-2011-287b0f5e3036c9f76549.json",
    "previous_wire": "9133b8b962c879c395a9125e78567d47dae2cd8c5f4b221b8da06ebbf0c52dc0",
    "file": "joplin-2011-bbea762ba1a842484b4f.json",
    "wire": "b9eabfcd3d794e438f7c43d5bc8618ce04685aa24bf0bf4c0dff2b2ec604f5a0"
  },
  "blackwell-1955": {
    "previous_file": "blackwell-1955-dcb7f27027e6e6192902.json",
    "previous_wire": "d14d75d302f1236b507e7e583420ff9c6ac7a6c0ee2c7807efa37f3fd3a62cd5",
    "file": "blackwell-1955-de028afdf56eed787a3e.json",
    "wire": "7c44f21d1f8279ec4e3988f167361a34db6612e5caab96300f72f2e5cd5f1030"
  },
  "udall-1955": {
    "previous_file": "udall-1955-33163d1731a0f30fae5e.json",
    "previous_wire": "8296d1156ba922652b7e8a708a7e3e267fec69a923f2a8aec360fbf5494d70cc",
    "file": "udall-1955-38073d38c17d165d603c.json",
    "wire": "f2f4f092e6317cae482906f03f3afbf9ae353df03dd3a0d08b0f9f1f25ccfd76"
  }
};
// Later edges gave El Reno ten more versions, oldest first. The footage register
// edge changed the Robinson rows only, and a later spacing edge put spaces back
// in two other source notes, so its reference item and that item's source stay exact.
// A source citation edge gave Moore one more version. It adds a source and an
// observation and changes no older row, so its reference item stays exact too.
// A wording recast edge gave Blackwell and Udall one more version each. Both
// reword the rows of the 1955 forecast document. That document is the reference
// item of Udall, so its step names the recast. Blackwell keeps its reference item.
// A second recast edge gave each of the two one more version. Blackwell's rewords its
// reference item, the NARA aerial photograph, and the source of that item. Udall's
// rewords the place note and the alt text of the forecast document.
// A first recast edge gave Joplin one more version. It rewords its reference item, the Friskey
// photograph, and the source of that item.
// A first recast edge gave Moore one more version after the citation. It rewords its reference
// item, the photograph of the medical center, and the source of that item.
// One more edge for each of Joplin, Blackwell, Moore and Udall rewords the notes that say why a source
// record belongs to the event, and keeps the reference item and its source exactly.
// The edge after that, for the same four, moves a note out of a reported time or place into the basis
// note beside it. The rows it changes are other rows, so the reference item and its source stay exact.
// A first recast edge gave Tuscaloosa one more version. It rewords its reference item, the figure of
// video frames, and the source of that item. A second one corrects the place of four other rows and
// rewords notes of other rows, so the reference item and its source stay exact.
// One more Joplin version changes no sentence. It lists the new digest of the chronology of the warning
// replay, which names a newer version of the dossier, so the reference item and its source stay exact.
// Then Joplin, Blackwell, Udall and Moore each put the word registered in their reader notes into plain words. The
// storm, photograph, cities and direction lists hold the phrases that touch the four reference items. The place of
// the Udall forecast and the one of the Moore photograph also lose a sentence, which their basis notes gain. The
// last Joplin version changes no sentence and lists the new digest of the chronology again.
const LATER_PUBLICATIONS={
  "joplin-2011": [
    {
      "previous_file": "joplin-2011-bbea762ba1a842484b4f.json",
      "previous_wire": "b9eabfcd3d794e438f7c43d5bc8618ce04685aa24bf0bf4c0dff2b2ec604f5a0",
      "file": "joplin-2011-c580b983243cd30eee54.json",
      "wire": "a8cabeec87bd10cb2e5bfb1106827c040b0faf5b7c3a3e505aa0bd1ef1055a88",
      "recast": "friskey"
    },
    {
      "previous_file": "joplin-2011-c580b983243cd30eee54.json",
      "previous_wire": "a8cabeec87bd10cb2e5bfb1106827c040b0faf5b7c3a3e505aa0bd1ef1055a88",
      "file": "joplin-2011-a491da0b1786231ed42c.json",
      "wire": "f3c3f21c53944cc194779dd15f9221c63828223a5c00a3a0d1097b298570f954"
    },
    {
      "previous_file": "joplin-2011-a491da0b1786231ed42c.json",
      "previous_wire": "f3c3f21c53944cc194779dd15f9221c63828223a5c00a3a0d1097b298570f954",
      "file": "joplin-2011-14ed0ee9ce58cc2cd7be.json",
      "wire": "226e6ce86cf67f0c3eeb6b4d656cb660fbf062ced9323fb7329259dd49031b47"
    },
    {
      "previous_file": "joplin-2011-14ed0ee9ce58cc2cd7be.json",
      "previous_wire": "226e6ce86cf67f0c3eeb6b4d656cb660fbf062ced9323fb7329259dd49031b47",
      "file": "joplin-2011-4f44a1575d1e6da818aa.json",
      "wire": "a712ae59e57779cb6c0fce7d15f7640850de0bd104736bb1249d8d22dc17a0ab"
    },
    {
      "previous_file": "joplin-2011-4f44a1575d1e6da818aa.json",
      "previous_wire": "a712ae59e57779cb6c0fce7d15f7640850de0bd104736bb1249d8d22dc17a0ab",
      "file": "joplin-2011-fbf42614fdb64d356c24.json",
      "wire": "19ffad62ceaa8e5a68533b447014775b8ba6d8735860dcc0df286603b09ddf8b"
    },
    {
      "previous_file": "joplin-2011-fbf42614fdb64d356c24.json",
      "previous_wire": "19ffad62ceaa8e5a68533b447014775b8ba6d8735860dcc0df286603b09ddf8b",
      "file": "joplin-2011-09d52d18a513473b5853.json",
      "wire": "c42f606973f689d777e297342ba1866e3a4f67a5a920359b455d0ce963fa3c22",
      "recast": "storm"
    },
    {
      "previous_file": "joplin-2011-09d52d18a513473b5853.json",
      "previous_wire": "c42f606973f689d777e297342ba1866e3a4f67a5a920359b455d0ce963fa3c22",
      "file": "joplin-2011-0235c4a2cca860cc04b1.json",
      "wire": "c069db829ba8e3039c1b68ae6be5534c6723f25e27421dec1ac9e8f6e0f9b94e"
    }
  ],
  "moore-2013": [
    {
      "previous_file": "moore-2013-5c2ac0ec0006b1eee3e0.json",
      "previous_wire": "b00333f3cc740e24dd9e8760e00f5ff640518b3ea543f4e7595ab42063c3965b",
      "file": "moore-2013-2c71bdb17f121b0c00af.json",
      "wire": "7ba85ca684ea557d3c9c2d2899c520ad8dfad7e3cdcf6c30711047ede4ea2a80"
    },
    {
      "previous_file": "moore-2013-2c71bdb17f121b0c00af.json",
      "previous_wire": "7ba85ca684ea557d3c9c2d2899c520ad8dfad7e3cdcf6c30711047ede4ea2a80",
      "file": "moore-2013-b598d0208963b633a6b4.json",
      "wire": "16df878f27f67ff65065c30c1608387060b6048fcf0c9c52763d622bf498c858",
      "recast": "medical"
    },
    {
      "previous_file": "moore-2013-b598d0208963b633a6b4.json",
      "previous_wire": "16df878f27f67ff65065c30c1608387060b6048fcf0c9c52763d622bf498c858",
      "file": "moore-2013-a212b870115b7dda201e.json",
      "wire": "b921c54d07c44d072b9f5a2fa7cd99c2ddd99fe2867ba8e05e4d4259264be244"
    },
    {
      "previous_file": "moore-2013-a212b870115b7dda201e.json",
      "previous_wire": "b921c54d07c44d072b9f5a2fa7cd99c2ddd99fe2867ba8e05e4d4259264be244",
      "file": "moore-2013-898f21a9451f0d565d2c.json",
      "wire": "4bdce0462ef88479d268e986ff3fa0802f55f7f8be3dd8dd287b52270fd94e14"
    },
    {
      "previous_file": "moore-2013-898f21a9451f0d565d2c.json",
      "previous_wire": "4bdce0462ef88479d268e986ff3fa0802f55f7f8be3dd8dd287b52270fd94e14",
      "file": "moore-2013-77a05726a3541d9b70d8.json",
      "wire": "93c5455f6ffbf78c540f76578bc444a48bf30627f195ba3105dbf33fd775eb08",
      "recast": "direction"
    }
  ],
  "el-reno-2013": [
    {
      "previous_file": "el-reno-2013-be9fdcbfb14a0da6b850.json",
      "previous_wire": "5b3c010a2440b44ed667108a4a8e986d82077eeebf49b3e459d97bc21019ae9a",
      "file": "el-reno-2013-43a94910978a0feaddcc.json",
      "wire": "30e49dada90e17051f8b3631d96d5233982ab636a79a69d6a44713934c748b6a"
    },
    {
      "previous_file": "el-reno-2013-43a94910978a0feaddcc.json",
      "previous_wire": "30e49dada90e17051f8b3631d96d5233982ab636a79a69d6a44713934c748b6a",
      "file": "el-reno-2013-f36f10f672a9e2e0a999.json",
      "wire": "2c32832275b12e084d4c31bc7610218776b362930fae3a070de93293c78c5752"
    },
    {
      "previous_file": "el-reno-2013-f36f10f672a9e2e0a999.json",
      "previous_wire": "2c32832275b12e084d4c31bc7610218776b362930fae3a070de93293c78c5752",
      "file": "el-reno-2013-ba698502f89d644549c0.json",
      "wire": "9611a840ffbd7dc5b6978d5f4687b3dedf2021168b65866d55401014ebd70876",
      "recast": "labels"
    },
    {
      "previous_file": "el-reno-2013-ba698502f89d644549c0.json",
      "previous_wire": "9611a840ffbd7dc5b6978d5f4687b3dedf2021168b65866d55401014ebd70876",
      "file": "el-reno-2013-1f93dbc7a57c2f187b8d.json",
      "wire": "532eeeaf32075028a9944b6027eca4cc6f18109814346789d17aeb2dffc3a802",
      "recast": "permission"
    },
    {
      "previous_file": "el-reno-2013-1f93dbc7a57c2f187b8d.json",
      "previous_wire": "532eeeaf32075028a9944b6027eca4cc6f18109814346789d17aeb2dffc3a802",
      "file": "el-reno-2013-36f880d7c23e5aa90ca3.json",
      "wire": "87da53b9ef3c71ea654c7444d0668b4b8206d0f550e42513773a6e022acce695",
      "recast": "words"
    },
    {
      "previous_file": "el-reno-2013-36f880d7c23e5aa90ca3.json",
      "previous_wire": "87da53b9ef3c71ea654c7444d0668b4b8206d0f550e42513773a6e022acce695",
      "file": "el-reno-2013-a8e2df981019736a0142.json",
      "wire": "ebeb1c453e3701459aad5f63468707b004d34f094fa542bc5c11f5b2116c47b8"
    },
    {
      "previous_file": "el-reno-2013-a8e2df981019736a0142.json",
      "previous_wire": "ebeb1c453e3701459aad5f63468707b004d34f094fa542bc5c11f5b2116c47b8",
      "file": "el-reno-2013-8bdcf08071e5956acdb9.json",
      "wire": "5cb35c2d1f1284144e76c9af8e20c9abf4a7c5f16a3a5b486d5cbd88de9ff1b2",
      "recast": "notes"
    },
    {
      "previous_file": "el-reno-2013-8bdcf08071e5956acdb9.json",
      "previous_wire": "5cb35c2d1f1284144e76c9af8e20c9abf4a7c5f16a3a5b486d5cbd88de9ff1b2",
      "file": "el-reno-2013-66eb662b280018119c29.json",
      "wire": "118f7cb30003766bd83397fe7268ba67a10bf29fb4f0bcadcdfe55d86bd02767"
    },
    {
      "previous_file": "el-reno-2013-66eb662b280018119c29.json",
      "previous_wire": "118f7cb30003766bd83397fe7268ba67a10bf29fb4f0bcadcdfe55d86bd02767",
      "file": "el-reno-2013-2364ebd07646b58ec0c6.json",
      "wire": "cc726406efc5d9bbbd85d0501eea7d6868b2e9341879c0ea2963637b1fca1bbd"
    },
    {
      "previous_file": "el-reno-2013-2364ebd07646b58ec0c6.json",
      "previous_wire": "cc726406efc5d9bbbd85d0501eea7d6868b2e9341879c0ea2963637b1fca1bbd",
      "file": "el-reno-2013-d038ea5d8b351e91eabd.json",
      "wire": "f3cb20199206ae3cded469becfe84bd361b3d725f9c4bcb07664ae93a8e4a5c9"
    },
    {
      "previous_file": "el-reno-2013-d038ea5d8b351e91eabd.json",
      "previous_wire": "f3cb20199206ae3cded469becfe84bd361b3d725f9c4bcb07664ae93a8e4a5c9",
      "file": "el-reno-2013-0f60011d17d7fcd41f88.json",
      "wire": "8d71cc0b5fa1a58de66b7bcc8b1a284e459d3d7e1275d836ca1f183473934339",
      "recast": "outline"
    }
  ],
  "blackwell-1955": [
    {
      "previous_file": "blackwell-1955-de028afdf56eed787a3e.json",
      "previous_wire": "7c44f21d1f8279ec4e3988f167361a34db6612e5caab96300f72f2e5cd5f1030",
      "file": "blackwell-1955-730bdb2c3d4a4b825b70.json",
      "wire": "b556ca45f4eada0027fbf8cd6f3386619f85b3dbbd872337e0b434c248dea062"
    },
    {
      "previous_file": "blackwell-1955-730bdb2c3d4a4b825b70.json",
      "previous_wire": "b556ca45f4eada0027fbf8cd6f3386619f85b3dbbd872337e0b434c248dea062",
      "file": "blackwell-1955-d80ed51936e78a547773.json",
      "wire": "17133007f31e0b15dc55bb3f8cc448b121bc2d3d9ab10cb21a73477ff43665b0",
      "recast": "aerial"
    },
    {
      "previous_file": "blackwell-1955-d80ed51936e78a547773.json",
      "previous_wire": "17133007f31e0b15dc55bb3f8cc448b121bc2d3d9ab10cb21a73477ff43665b0",
      "file": "blackwell-1955-27618bc8d5a5bfd1ff7e.json",
      "wire": "3a0bdba412806a86fa371ecbbb68a51cfcf5a8397dd66a08c33b2a564418c1b5"
    },
    {
      "previous_file": "blackwell-1955-27618bc8d5a5bfd1ff7e.json",
      "previous_wire": "3a0bdba412806a86fa371ecbbb68a51cfcf5a8397dd66a08c33b2a564418c1b5",
      "file": "blackwell-1955-61bddac200024e4f99a2.json",
      "wire": "5df8e968082d3811b07160730c5fc13d3643799d1fc417e1c0e0c5ac89c43d6a"
    },
    {
      "previous_file": "blackwell-1955-61bddac200024e4f99a2.json",
      "previous_wire": "5df8e968082d3811b07160730c5fc13d3643799d1fc417e1c0e0c5ac89c43d6a",
      "file": "blackwell-1955-d31f14fab5cb21d616f1.json",
      "wire": "577ac7da990c3ecffc640030a575c85294545e4f6c39013b8d3b9b3e97dd925a"
    },
    {
      "previous_file": "blackwell-1955-d31f14fab5cb21d616f1.json",
      "previous_wire": "577ac7da990c3ecffc640030a575c85294545e4f6c39013b8d3b9b3e97dd925a",
      "file": "blackwell-1955-b8123e9a745430bc5b49.json",
      "wire": "f1c8ca1d16974fe54e82dbcd3c287e8abb790224ac321f81d4f26301eac1172d",
      "recast": "photograph"
    }
  ],
  "udall-1955": [
    {
      "previous_file": "udall-1955-38073d38c17d165d603c.json",
      "previous_wire": "f2f4f092e6317cae482906f03f3afbf9ae353df03dd3a0d08b0f9f1f25ccfd76",
      "file": "udall-1955-0a9e6770c39b8597521b.json",
      "wire": "565c301037d468f25cb67a81d420955b2155b3db28638102b6c23ecc5e417276",
      "recast": "forecast"
    },
    {
      "previous_file": "udall-1955-0a9e6770c39b8597521b.json",
      "previous_wire": "565c301037d468f25cb67a81d420955b2155b3db28638102b6c23ecc5e417276",
      "file": "udall-1955-3fb81acfc9200aa2fd9b.json",
      "wire": "eb839ed5d50552d555e2e756fba1bce18521ea549fc8756df189a1d06e86d399",
      "recast": "document"
    },
    {
      "previous_file": "udall-1955-3fb81acfc9200aa2fd9b.json",
      "previous_wire": "eb839ed5d50552d555e2e756fba1bce18521ea549fc8756df189a1d06e86d399",
      "file": "udall-1955-d489fead05c0abfebdac.json",
      "wire": "1dbae20f7efed470c170665817b862a8a0a9fd72606d8ebdc3039cce85106e58"
    },
    {
      "previous_file": "udall-1955-d489fead05c0abfebdac.json",
      "previous_wire": "1dbae20f7efed470c170665817b862a8a0a9fd72606d8ebdc3039cce85106e58",
      "file": "udall-1955-a29df06f6815eb44950e.json",
      "wire": "74232d613ff8d50dde692adc26b25e5a8c3fb87890bce95eb7988682fe67e325"
    },
    {
      "previous_file": "udall-1955-a29df06f6815eb44950e.json",
      "previous_wire": "74232d613ff8d50dde692adc26b25e5a8c3fb87890bce95eb7988682fe67e325",
      "file": "udall-1955-3a46214c304f4c51f3a1.json",
      "wire": "7fadca0adcbb9cb830077877d8ea81e6f0c99f198276b51ccb1a6e38535cf4da",
      "recast": "cities"
    }
  ],
  "tuscaloosa-birmingham-2011": [
    {
      "previous_file": "tuscaloosa-birmingham-2011-8f81c2eb355da5d9dc72.json",
      "previous_wire": "22b204454d86d3b7891bc307aa5b90395278d893db4ac25f4aeb852798da0d5d",
      "file": "tuscaloosa-birmingham-2011-7b36033b05d4a9ec154b.json",
      "wire": "fcba5e6a31ccb94b56cf6f028b7ab219821b0edd9fe03202648085459fe634e5",
      "recast": "frames"
    },
    {
      "previous_file": "tuscaloosa-birmingham-2011-7b36033b05d4a9ec154b.json",
      "previous_wire": "fcba5e6a31ccb94b56cf6f028b7ab219821b0edd9fe03202648085459fe634e5",
      "file": "tuscaloosa-birmingham-2011-79e5223eb73e6b5d43ca.json",
      "wire": "d9b49e474d3e24ded89e5888113bb7a2c9f7a1d9e56a6b3c885991c6a7dc2ce0"
    }
  ]
};
// A wording recast edge then rewrote six phrases around the values Nick Nolte
// reported, a second one rewrote three sentences about his permission and
// what he reported, and a third rewrote the rest of that kind of wording. After
// each, the reference item and that item's source differ from the earlier ones
// by that edge's exact replacements only, and at least one of them changed. A fourth
// recast reworded other rows and kept the reference item and its source exactly. A fifth
// reached the locator, the place basis and one review note of the reference item and the
// locator of its source, and the notes list holds the phrases that touch them. A sixth
// recast reworded other rows and kept both exactly. A seventh changed no row at all. It
// names the new digest of the configuration file among the inputs of the dossier. An eighth
// changed no row either. The dossier lists its own entry of that file from then on, and
// Joplin and Blackwell have the same step. A ninth reworded one sentence in the
// limits of the reference item.
// The forecast list holds the nine phrases the first Udall and Blackwell edges share. The aerial
// and document lists hold the phrases of the second edges that touch each reference item.
const RECASTS={forecast:[
 ['A broad severe-weather forecast and its later caption',
  'A broad severe weather forecast and its later caption'],
 ['NWS Wichita archive, Second Warning Issued link; complete 608 by 436 pixel image including the typewritten forecast and later archive caption. Issue, valid-period and caption broadcast labels are kept distinct.',
  'NWS Wichita archive, Second Warning Issued link. Complete 608 by 436 pixel image including the typewritten forecast and later archive caption. Issue, valid period and caption broadcast labels are kept distinct.'],
 ['Original JPEG SHA256 8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5; 76308 bytes.',
  'Original JPEG SHA256 8de7b776fc25c87834a9277c77c2a6b10939b4618984dbefe450e621584304a5, 76308 bytes.'],
 ['Reproduced under the NWS default public-domain use policy at',
  'Reproduced under the NWS default public domain use policy at'],
 ['identifies a separate third-party credit or contrary rights notice.',
  'identifies a separate credit to a third party or a contrary rights notice.'],
 ['This item-specific basis does not clear unrelated newspaper scans.',
  'This basis, specific to this item, does not clear unrelated newspaper scans.'],
 ['across a large city-defined region and requests immediate broadcast. Its heading has May 25 and an overtyped 4.36 PM issue label; the forecast period is 4.30 PM to 10 PM.',
  'across a large region defined by cities, and requests immediate broadcast. Its heading has May 25 and an overtyped 4.36 PM issue label. The forecast period is 4.30 PM to 10 PM.'],
 ['The city-defined area is not converted into a polygon or explicit Blackwell warning.',
  'The area defined by cities is not converted into a polygon or explicit Blackwell warning.'],
 ['No human warning-receipt study, time calibration or spatial registration is claimed.',
  'No human study of warning receipt, no time calibration and no spatial registration is claimed.']
],labels:[
 ['Creator-reported label: ','Label reported by the creator: '],
 ['The movie marks are creator-reported navigation guides.','The movie marks are navigation guides reported by the creator.'],
 ['Still-label offsets of 0, 22 and 85 seconds and creator movie-guide offsets of 0, 21 and 86 seconds remain distinct.',
  'The still labels are offset by 0, 22 and 85 seconds and the movie guides of the creator by 0, 21 and 86 seconds, and the two sets remain distinct.'],
 ['Used with Nick Nolte\u2019s item-specific permission for unchanged copies of','Used with Nick Nolte\u2019s permission, specific to each item, for unchanged copies of'],
 ['exports from his roof-mounted GoPro recording.','exports from the recording made by his GoPro mounted on the roof.'],
 ['He reports using the GPS-equipped Sony HDR-PJ710V recording as a time reference','He reports using the GPS equipped Sony HDR-PJ710V recording as a time reference']
],permission:[
 ['Creator attribution on the three unchanged published JPEGs and item-specific documentary permission reviewed October 15, 2026.',
  'Creator attribution on the three unchanged published JPEGs and documentary permission, specific to each item, reviewed October 15, 2026.'],
 ['The three full JPEGs have separate item-specific permission records; the Commons photograph keeps its separate license.',
  'The three full JPEGs have separate records of permission, specific to each item. The Commons photograph keeps its separate license.'],
 ['Creator-reported export, timing and approximate camera context reviewed separately.',
  'The export, timing and approximate camera context reported by the creator were reviewed separately.']
],words:[
 ['Original creator-linked public watch page and nearby timestamped link only.',
  'Original public watch page linked by the creator, and nearby timestamped link only.'],
 ['Individual camera and still-exposure assignment remain unknown.',
  'The camera and the exposure behind each still remain unknown.'],
 ['The Commons original-work description names Nick Nolte as author and copyright claimant. This attribution belongs to this photograph; no footage ownership or camera record is transferred.',
  'The Commons description records the photograph as original work and names Nick Nolte as author and copyright claimant. This attribution belongs to this photograph. No footage ownership or camera record is transferred.'],
 ['Commons description, original-work attribution, CC BY-SA 3.0 notice,',
  'Commons description, attribution as original work, CC BY-SA 3.0 notice,'],
 ['Selected source-page fields read October 12, 2026.',
  'Selected fields of the source page were read on October 12, 2026.'],
 ['Exact original bytes match the source SHA1; no source video was used.',
  'Exact original bytes match the source SHA1. No source video was used.'],
 ['Preserve Nick Nolte credit, source/license links and unchanged-image statement.',
  'Preserve Nick Nolte credit, source/license links and the statement that the image is unchanged.'],
 ['Compatible broad cloud arrangement and lightning-lit left region; publication processing and exact exposure remain unknown.',
  'Compatible broad cloud arrangement and left region lit by lightning. Publication processing and exact exposure remain unknown.'],
 ['Illumination differs from the lightning-lit published second still; exact exposure remains unknown.',
  'Illumination differs from the published second still, which is lit by lightning. Exact exposure remains unknown.'],
 ['Exact source exposure, original-camera assignment, absolute clock accuracy,',
  'Exact source exposure, assignment to the original camera, absolute clock accuracy,'],
 ['No camera-original or complete movie digest is claimed.',
  'No digest of the camera original or of the complete movie is claimed.'],
 ['The visible bottom mark reads 23:10Z; the exposure second',
  'The visible bottom mark reads 23:10Z. The exposure second'],
 ['The visible bottom mark reads 23:12Z; the exposure second',
  'The visible bottom mark reads 23:12Z. The exposure second'],
 ['The visible condensation, surveyed damage and radar-measured winds describe different aspects of the tornado.',
  'The visible condensation, the surveyed damage and the winds measured by radar describe different aspects of the tornado.'],
 ['toward a green-gray storm.',
  'toward a greenish gray storm.'],
 ['Related full-size first published photograph; not movie capture metadata',
  'Related first published photograph, full size, not movie capture metadata'],
 ['All 120 ordered source presentations inspected in 20 six-frame half-scale tiles, plus full-size endpoints; independent second reviewer repeated this coverage.',
  'All 120 ordered source presentations inspected in 20 tiles of six frames at half scale, plus the endpoints at full size. An independent second reviewer repeated this coverage.'],
 ['; encoded endpoints inspected.',
  '. Encoded endpoints inspected.']
],notes:[
 ['retains an early EF-5 label; the final official damage rating is EF3.',
  'retains an early EF-5 label. The final official damage rating is EF3.'],
 ['.jpg; complete published 1920 by 1080 JPEG,',
  '.jpg, the complete published 1920 by 1080 JPEG,'],
 ['Attributed recalled camera context only; no surveyed camera or tornado point.',
  'Attributed recalled camera context only, with no surveyed camera or tornado point.'],
 ['EXIF times have no authenticated UTC offset; the first retains raw IPTC',
  'EXIF times have no authenticated UTC offset, and the first retains raw IPTC']
],aerial:[
 ['Exact original publication identified by source card; inspection scope is recorded separately.',
  'Exact original publication identified by source card. Inspection scope is recorded separately.'],
 ['No full-resolution pixel-by-pixel or human review is claimed.',
  'No pixel by pixel review at full resolution and no human review is claimed.'],
 ['The file page associates the record with 25 May 1955; that date is not adopted as an exposure time.',
  'The file page associates the record with 25 May 1955. That date is not adopted as an exposure time.'],
 ['Source event association only; camera and feature coordinates remain unregistered.',
  'Source event association only. Camera and feature coordinates remain unregistered.'],
 ['Aerial black-and-white view of destroyed houses, debris-covered streets and damaged trees in Blackwell.',
  'Aerial black and white view of destroyed houses, damaged trees and streets covered in debris in Blackwell.'],
 ['Its upper annotation identifies the storm date and a night-time label, while the photographic scene is daylight.',
  'Its upper annotation identifies the storm date and a nighttime label, while the photographic scene is daylight.'],
 ['The camera, street-level coordinates, individual failure times and photographer remain unregistered.',
  'The camera, street level coordinates, individual failure times and photographer remain unregistered.'],
 ['The item supplied through the NARA/Commons cooperation lists PD-USGov, attributing federal official-duty work.',
  'The item supplied through the NARA/Commons cooperation lists PD-USGov, attributing federal work done as an official duty.'],
 ['Individual photographer and exact capture time are unestablished; no blanket government-hosted-image permission is inferred.',
  'Individual photographer and exact capture time are unestablished. No blanket permission for images hosted by the government is inferred.']
],document:[
 ['Attributed document wording only; no registered location, warning polygon or camera point.',
  'Attributed document wording only, with no registered location, warning polygon or camera point.'],
 ['Typewritten severe-weather forecast with an overtyped issue time and immediate-broadcast request, above a later caption dated May 25, 1955.',
  'Typewritten severe weather forecast with an overtyped issue time and a request for immediate broadcast, above a later caption dated May 25, 1955.']
],friskey:[
 ['Attributed source text only; no registered point.',
  'Attributed source text only, with no registered point.'],
 ['File history and structured-data inception.',
  'File history and structured data inception.'],
 ['while its structured-data inception field says March 21, 2025.',
  'while the inception field of its structured data says March 21, 2025.'],
 ['Selected file-page text inspected October 6, 2026.',
  'Selected text of the file page inspected October 6, 2026.'],
 ['source and license links, and unchanged-image statement. Any adaptation would require applicable share-alike terms.',
  'source and license links, and the statement that the image is unchanged. Any adaptation would require applicable share alike terms.']
],medical:[
 ['command-post caption',
  'command post caption'],
 ['Third-party tornado photographs',
  'Third party tornado photographs'],
 ['local time; underlying incident and radio logs were not inspected.',
  'local time. Underlying incident and radio logs were not inspected.'],
 ['Preliminary labels and older interpretations persist; not a recovered 2013 page edition.',
  'Preliminary labels and older interpretations persist. This is not a recovered 2013 page edition.'],
 ['use the NWS government-material policy after exact item review.',
  'use the NWS policy on government material after exact item review.'],
 ['other third-party contributions do not inherit that basis.',
  'other third party contributions do not inherit that basis.'],
 ['Complete metadata-stripped publication copies independently viewed during authoring.',
  'Complete publication copies, stripped of metadata, independently viewed during authoring.'],
 ['Pixel equality and full-frame preservation are recorded',
  'Pixel equality and preservation of the full frame are recorded'],
 ['or historical-clock alignment is inferred.',
  'or alignment with a historical clock is inferred.'],
 ['This is a following-day aftermath view.',
  'This is an aftermath view from the following day.'],
 ['NWS Damage Photos group introduction; no capture hour or independently checked clock.',
  'NWS Damage Photos group introduction, with no capture hour or independently checked clock.']
],outline:[
 ['No physical shape, width, lens or complete tornado boundary is registered.',
  'No physical shape, width, lens or complete tornado boundary has been established.']
],frames:[
 ['not camera-original frame files.',
  'not original camera frame files.'],
 ['No camera or visible-feature coordinates inferred.',
  'No camera or visible feature coordinates inferred.'],
 ['Three annotated video-frame panels',
  'Three annotated video frame panels'],
 ['are retained; the publication says the times are estimated.',
  'are retained. The publication says the times are estimated.'],
 ['Three published film-frame panels',
  'Three published film frame panels'],
 ['its camera-original frames',
  'its original camera frames'],
 ['or an exhibit-clock alignment.',
  'or an alignment with the exhibit clock.'],
 ['continuous-motion sequence',
  'continuous motion sequence'],
 ['Item-specific published-figure reuse basis, with author',
  'Reuse basis for a published figure, specific to the item, with author'],
 ['Camera-original footage, exact exposure correspondence, complete films, audio, independent clocks, camera calibration and historical appearance registration.',
  'Original camera footage, exact exposure correspondence, complete films, audio, independent clocks, camera calibration and the time and camera position of the historical appearance.']
],storm:[
 ['Exact camera location and capture time remain unregistered.',
  'Exact camera location and capture time have not been established.'],
 ['reuse and unregistered camera/clock are recorded separately.',
  'reuse and the unestablished time and position of the camera are recorded separately.'],
 ['No human footage review or registration is claimed.',
  'No human footage review, established time or camera position is claimed.']
],photograph:[
 ['The camera, street level coordinates, individual failure times and photographer remain unregistered.',
  'The camera position, street level coordinates, individual failure times and photographer have not been established.']
],cities:[
 ['no time calibration and no spatial registration is claimed.',
  'no time calibration and no map position is claimed.'],
 ['A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita. This is attributed area wording, not a plotted warning polygon or explicit Blackwell receipt.',
  'A broad region described through Dodge City, Amarillo, Wichita Falls, Ardmore and Wichita.'],
 ['Attributed document wording only, with no registered location, warning polygon or camera point.',
  'Attributed document wording only, with no registered location, warning polygon or camera point. The forecast describes its area by five cities. It does not show that it was received in Blackwell.']
],direction:[
 ['Moore Medical Center in the background, looking ENE as reported by the caption. Camera position unregistered.',
  'Moore Medical Center in the background, looking ENE as reported by the caption.'],
 ['Source caption, group attribution and inspected complete image. No camera registration.',
  'Source caption, group attribution and inspected complete image. No camera registration. The caption gives the direction of the view. It does not give the position of the camera.']
]};
const recastWith=pairs=>{
 const recast=value=>typeof value==='string'?pairs.reduce((text,[old,next])=>text.split(old).join(next),value):
  Array.isArray(value)?value.map(recast):value&&typeof value==='object'?Object.fromEntries(Object.entries(value).map(([key,item])=>[key,recast(item)])):value;
 return recast;
};
const newestOf=event=>LATER_PUBLICATIONS[event]?.at(-1);
const CURRENT_REFERENCES={...REFERENCES};
const currentIndex=JSON.parse(await readFile(new URL('../../web/archive/index.json',import.meta.url),'utf8'));
for(const[event,promotion]of Object.entries(REVIEWED_PUBLICATIONS)){
 const previous=REFERENCES[event],entry=currentIndex.events.find(row=>row.id===event),spaced=newestOf(event)??SPACED_PUBLICATIONS[event];
 assert.equal(entry.file,'archive/'+(spaced?.file??promotion.file));assert.equal(entry.file_sha256,spaced?.wire??promotion.wire);
 const beforeBytes=await readFile(new URL('../../web/archive/'+previous.file,import.meta.url));
 const afterBytes=await readFile(new URL('../../web/archive/'+promotion.file,import.meta.url));
 assert.equal(createHash('sha256').update(beforeBytes).digest('hex'),promotion.previous_wire);
 assert.equal(createHash('sha256').update(afterBytes).digest('hex'),promotion.wire);
 const before=JSON.parse(beforeBytes.toString('utf8')),after=JSON.parse(afterBytes.toString('utf8'));
 const beforeItem=before.media.find(row=>row.id===previous.media),afterItem=after.media.find(row=>row.id===previous.media);
 assert.ok(beforeItem&&afterItem);assert.deepEqual(afterItem,beforeItem,'Exact reference, timing, rights and image identity survive '+event);
 assert.deepEqual(after.sources.find(row=>row.id===beforeItem.source_id),before.sources.find(row=>row.id===beforeItem.source_id));
 CURRENT_REFERENCES[event]={...previous,file:promotion.file};
}
for(const[event,spaced]of Object.entries(SPACED_PUBLICATIONS)){
 const previous=CURRENT_REFERENCES[event],entry=currentIndex.events.find(row=>row.id===event),newest=newestOf(event)??spaced;
 assert.equal(previous.file,spaced.previous_file);
 assert.equal(entry.file,'archive/'+newest.file);assert.equal(entry.file_sha256,newest.wire);
 const beforeBytes=await readFile(new URL('../../web/archive/'+spaced.previous_file,import.meta.url));
 const afterBytes=await readFile(new URL('../../web/archive/'+spaced.file,import.meta.url));
 assert.equal(createHash('sha256').update(beforeBytes).digest('hex'),spaced.previous_wire);
 assert.equal(createHash('sha256').update(afterBytes).digest('hex'),spaced.wire);
 const before=JSON.parse(beforeBytes.toString('utf8')),after=JSON.parse(afterBytes.toString('utf8'));
 const beforeItem=before.media.find(row=>row.id===previous.media),afterItem=after.media.find(row=>row.id===previous.media);
 assert.ok(beforeItem&&afterItem);assert.ok(spacedOnly(beforeItem,afterItem),'Only inserted spaces separate the reference items of '+event);
 assert.ok(spacedOnly(before.sources.find(row=>row.id===beforeItem.source_id),after.sources.find(row=>row.id===beforeItem.source_id)));
 assert.ok(!spacedOnly(beforeItem,{...afterItem,id:afterItem.id+'x'}),'The comparison refuses a changed identifier');
 CURRENT_REFERENCES[event]={...previous,file:spaced.file};
}
for(const[event,steps]of Object.entries(LATER_PUBLICATIONS)){
 const entry=currentIndex.events.find(row=>row.id===event),newest=steps.at(-1);
 assert.equal(entry.file,'archive/'+newest.file);assert.equal(entry.file_sha256,newest.wire);
 for(const later of steps){
  const previous=CURRENT_REFERENCES[event];
  assert.equal(previous.file,later.previous_file);
  const beforeBytes=await readFile(new URL('../../web/archive/'+later.previous_file,import.meta.url));
  const afterBytes=await readFile(new URL('../../web/archive/'+later.file,import.meta.url));
  assert.equal(createHash('sha256').update(beforeBytes).digest('hex'),later.previous_wire);
  assert.equal(createHash('sha256').update(afterBytes).digest('hex'),later.wire);
  const before=JSON.parse(beforeBytes.toString('utf8')),after=JSON.parse(afterBytes.toString('utf8'));
  const beforeItem=before.media.find(row=>row.id===previous.media),afterItem=after.media.find(row=>row.id===previous.media);
  const beforeSource=before.sources.find(row=>row.id===beforeItem?.source_id);
  assert.ok(beforeItem&&afterItem);
  if(later.recast){
   const recast=recastWith(RECASTS[later.recast]),afterSource=after.sources.find(row=>row.id===beforeItem.source_id);
   assert.notDeepEqual([afterItem,afterSource],[beforeItem,beforeSource],'The recast edge rewords the reference item or its source of '+event);
   assert.deepEqual(afterItem,recast(beforeItem),'Only the named recasts separate the reference items of '+event);
   assert.deepEqual(afterSource,recast(beforeSource));
  }else{
   assert.deepEqual(afterItem,beforeItem,'A later edge keeps the reference item of '+event);
   assert.deepEqual(after.sources.find(row=>row.id===beforeItem.source_id),beforeSource);
  }
  CURRENT_REFERENCES[event]={...previous,file:later.file};
 }
}
const ABORTED=/Target page, context or browser has been closed|Request with the provided ID does not exist|Invalid InterceptionId|No resource with given identifier|interception.*(?:not found|cancelled|canceled)|request.*(?:cancelled|canceled|aborted)|Route is already handled/i;
const NATIVE_ABORT=/abort|cancel|NS_BINDING_ABORTED/i;
const small=error=>({name:String(error.name).slice(0,64),message:String(error.message).slice(0,240)});
function deferred(){let resolve;const promise=new Promise(value=>{resolve=value;});return{promise,resolve};}
async function bounded(promise,label,ms=10000){let timer;try{return await Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error(label+' exceeded '+ms+'ms')),ms);})]);}finally{clearTimeout(timer);}}
async function frames(page){await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));}
const sceneId=kind=>kind==='form'?'scene':'wind-field';

// Register this before fixture's context-close hook. No response is fetched or
// copied: a positive held request is continued once, through the loopback server.
function ownedScope(t){
 let page,original=null,last=Date.now(),requests=0,documentSequence=0;
 const pending=new Set(),holds=[],routeTasks=new Set(),faults=[];
 const requestRows=new Map(),epoch=Date.now();
 const elapsed=()=>Date.now()-epoch;
 const requestIdentity=request=>requestRows.get(request)?.id??null;
 const documentState=async()=>{
  if(!page||page.isClosed())return{unavailable:'Owned page is absent or closed'};
  try{return await bounded(page.evaluate(()=>({url:location.href,timeOrigin:performance.timeOrigin,ready:document.readyState,event:document.getElementById('lab-reference-evidence')?.dataset.event??null,referenceState:document.getElementById('lab-reference-evidence')?.dataset.state??null})),'Read-only document diagnostic',1000);}
  catch(error){return{unavailable:small(error)};}
 };
 const fail=error=>{if(faults.length<24)faults.push(typeof error==='string'?error:small(error));};
 const record={holds:[],requests:0,rendering:null,scope:'Isolated controlled loading and geometry. No physical phone, historical fit or GPU measurement.'};
 t.after(async()=>{
  let cleanup=null;
  record.documentBeforeCleanup=await documentState();
  try{
   for(const hold of holds)hold.open.resolve();
   await bounded(Promise.all(holds.filter(hold=>hold.started).map(hold=>hold.done.promise)),'Held route retirement');
   const until=Date.now()+10000;
   while(pending.size||routeTasks.size||Date.now()-last<150){assert.ok(Date.now()<until,'Native request retirement exceeded 10000ms');await new Promise(resolve=>setTimeout(resolve,20));}
   assert.deepEqual(faults,[],'Unexpected request or route failure');
   record.drained=true;
  }catch(error){cleanup=error;record.cleanup=small(error);}
  try{if(page&&!page.isClosed())await page.evaluate(()=>window.__atlasViewportWatch?.stop());}catch(error){cleanup??=error;record.observationCleanup=small(error);}
  record.requests=requests;record.pending=pending.size;record.routeTasks=routeTasks.size;record.faults=faults;
  record.holds=holds.map(hold=>({stage:hold.phase,event:hold.event,started:hold.started,requestId:requestIdentity(hold.request),url:hold.request?.url().slice(0,240),method:hold.request?.method(),resource:hold.request?.resourceType(),retirement:hold.retirement,declaredSynthetic503:hold.failure,nativeFailure:hold.nativeFailure,failureClassification:hold.failureClassification??null,delivery:hold.delivery}));
  // Diagnostic selection is finite and never retires or reclassifies a request.
  // Preserve pending, failed and held identities first, then recent ordinary work.
  const selected=new Set([...pending].slice(-20));
  const priority=[...[...requestRows].filter(([,row])=>row.terminal==='failed').map(([request])=>request).reverse(),...holds.map(hold=>hold.request).filter(Boolean),...[...requestRows.keys()].reverse()];
  for(const request of priority){if(selected.size>=20)break;selected.add(request);}
  record.requestLifecycle={observedRows:requestRows.size,pendingIds:[...pending].map(requestIdentity).slice(-20),pendingDetailsTruncated:pending.size>20,failedNativeRequests:[...requestRows.values()].filter(row=>row.terminal==='failed').length,rows:[...selected].map(request=>requestRows.get(request)??{id:null,missing:true})};
  record.documentAfterCleanup=await documentState();
  if(original)record.original=small(original);
  const summary=JSON.stringify(record);assert.ok(Buffer.byteLength(summary,'utf8')<=32768,'Finite viewport diagnostic exceeds 32768 bytes');t.diagnostic('LAB_VIEWPORT '+summary);
  if(cleanup&&!original)throw cleanup;
 });
 return{
  record,
  documentSequence(){return documentSequence;},
  original(error){original=error;},
  attach(value){
   page=value;
   page.on('framenavigated',frame=>{if(frame===page.mainFrame())documentSequence++;});
   page.on('request',request=>{
    pending.add(request);last=Date.now();requests++;
    if(requestRows.size<256){let frameURL;try{frameURL=request.frame().url();}catch(error){frameURL='Unavailable: '+String(error.message);}
     const url=request.url();requestRows.set(request,{id:requests,url:url.slice(0,240),urlTruncated:url.length>240,method:request.method().slice(0,16),resource:request.resourceType().slice(0,24),frameURL:frameURL.slice(0,160),frameURLTruncated:frameURL.length>160,documentSequenceAtRequest:documentSequence,navigationRequest:request.isNavigationRequest(),observedMs:elapsed(),responseStatus:null,responseType:null,terminal:'pending',terminalEvents:[]});}
    if(requests>256){fail('Per-case request bound exceeded');page.context().close().catch(fail);}
   });
   page.on('response',response=>{const row=requestRows.get(response.request());if(row){row.responseStatus=response.status();row.responseType=(response.headers()['content-type']??null)?.slice(0,120)??null;row.responseMs=elapsed();}last=Date.now();});
   page.on('requestfinished',request=>{pending.delete(request);last=Date.now();const row=requestRows.get(request);if(row){row.terminal='finished';row.finishedMs=elapsed();if(row.terminalEvents.length<3)row.terminalEvents.push('finished');}});
   page.on('requestfailed',request=>{
    pending.delete(request);last=Date.now();const hold=holds.find(row=>row.request===request),error=String(request.failure()?.errorText??'Unknown native request failure').slice(0,240);
    const row=requestRows.get(request);if(row){row.terminal='failed';row.failure=error.slice(0,120);row.failedMs=elapsed();if(row.terminalEvents.length<3)row.terminalEvents.push('failed');}
    // The declared unsuccessful response is intentionally cancelled by the
    // bounded reader. Keep its native failed row; it is never a positive body.
    const declared503=hold?.failure===true&&row&&!row.urlTruncated&&row.url===hold.url&&row.method==='GET'&&row.resource==='fetch'&&row.responseStatus===503&&row.responseType==='text/plain'&&NATIVE_ABORT.test(error);
    if(declared503){hold.nativeFailure=error;hold.failureClassification='Declared synthetic 503 response-body cancellation';row.failureClassification=hold.failureClassification;}
    else if(hold?.retirement&&NATIVE_ABORT.test(error)){hold.nativeFailure=error;if(row)row.failureClassification='Explicitly retired held request';}
    else fail('Unexpected native request failure: '+error);
   });
  },
  async hold(event,phase,{failure=false}={}){
   const ref=CURRENT_REFERENCES[event];if(phase==='article')assert.equal(event,'moore-2013');
   const pathname=phase==='article'?'moore.html':phase==='index'?'archive/index.json':phase==='dossier'?'archive/'+ref.file:ref.asset;
   const hold={event,phase,url:base+'/'+pathname,failure,arrived:deferred(),open:deferred(),done:deferred(),started:false,request:null,retirement:null,nativeFailure:null,delivery:null};holds.push(hold);
   await page.route(base+'/'+pathname,route=>{
    const request=route.request();
    if(hold.started)return route.continue();
    hold.started=true;hold.request=request;
    const task=(async()=>{
     try{
      assert.equal(request.method(),'GET');assert.equal(request.resourceType(),phase==='article'?'document':'fetch');assert.equal(request.url(),base+'/'+pathname);
      if(phase==='article'){assert.equal(request.isNavigationRequest(),true);assert.equal(request.frame(),page.mainFrame());}
      hold.arrived.resolve();await hold.open.promise;
      if(failure){await route.fulfill({status:503,contentType:'text/plain',body:'Declared local documentary loading failure'});hold.delivery='declared synthetic 503';}
      else{await route.continue();hold.delivery='native continuation';}
     }catch(error){
      hold.delivery={error:small(error)};
      if(!(hold.retirement&&hold.nativeFailure&&ABORTED.test(error.message))){fail(error);try{await route.abort();}catch(abort){fail(abort);}}
     }finally{hold.done.resolve();last=Date.now();}
    })();routeTasks.add(task);task.catch(fail).finally(()=>{routeTasks.delete(task);last=Date.now();});return task;
   });
   return{
    wait:()=>bounded(hold.arrived.promise,'Actual '+phase+' request arrival'),
    release:async()=>{hold.open.resolve();await bounded(hold.done.promise,'Held '+phase+' continuation');},
    async terminal(){
     const until=Date.now()+10000;
     while(!['finished','failed'].includes(requestRows.get(hold.request)?.terminal)){assert.ok(Date.now()<until,'Actual '+phase+' native terminal exceeded 10000ms');await new Promise(resolve=>setTimeout(resolve,20));}
     const row=requestRows.get(hold.request);return{id:row.id,url:row.url,method:row.method,resource:row.resource,responseStatus:row.responseStatus,terminal:row.terminal,failure:row.failure??null};
    },
    retire(reason){hold.retirement=reason;},
   };
  },
  async quiet(label){
   const until=Date.now()+10000;
   while(pending.size||routeTasks.size||Date.now()-last<150){assert.ok(Date.now()<until,label+' exceeded 10000ms');await new Promise(resolve=>setTimeout(resolve,20));}
  },
 };
}

// The page gives a documentary check ten seconds from its start. In Chromium on
// the hosted runners the first drawing of a Form page at 1280 px can keep the
// page busy for seven to nine of them, so a check held open here could end
// before the test read it. These tests get a limit past their own timeout. The
// two tests of the limit set visitorLimit, keep the ten seconds a visitor has
// and start the check on a page that is already drawn.
async function longerLimit(page){
 const limit='const DEADLINE_MS=10000;',source=await readFile(new URL('../../web/lab-reference-view.mjs',import.meta.url),'utf8');
 assert.equal(source.split(limit).length,2,'The page states its ten second limit once');
 await page.route(base+'/lab-reference-view.mjs',route=>route.fulfill({contentType:'text/javascript',body:source.replace(limit,'const DEADLINE_MS=60000;')}));
}
async function run(t,spec,body){
 const scope=ownedScope(t);
 try{
  const page=await fixture(t,{viewport:{width:spec.width,height:900},colorScheme:spec.scheme,reducedMotion:'reduce',serviceWorkers:'block'});scope.attach(page);
  if(!spec.visitorLimit)await longerLimit(page);
  await page.addInitScript(()=>{
   localStorage.setItem('tornado-atlas-appearance','system');
   const original=window.scrollBy;
   window.__atlasViewportScrollCalls=[];
   window.scrollBy=function(...args){
    const calls=window.__atlasViewportScrollCalls;if(calls.length<64)calls.push({at:performance.now(),top:typeof args[0]==='object'?args[0]?.top:args[1]});
    return Reflect.apply(original,this,args);
   };
  });
  await body(page,scope);
 }catch(error){scope.original(error);throw error;}
}
async function open(page,spec,held){
 await page.goto(base+'/'+(spec.kind==='form'?'study.html':'wind.html')+(held?'?event='+spec.event:''),{waitUntil:'domcontentloaded'});
 await page.locator('#lab-context[data-experiment-ready="true"]').waitFor();await held?.wait();
 if(spec.kind==='form'){
  await page.waitForFunction(()=>!document.getElementById('motion').disabled||!document.getElementById('scene-failure').hidden);
  // These cases inspect native manual controls while documentary work is held.
  // New entry pages default to an authored sequence, which disables those controls.
  await page.locator('#sequence-enabled').uncheck();
  assert.equal(await page.locator('#sequence-enabled').isChecked(),false);
  assert.equal(await page.locator('#shape').isEnabled(),true);
  assert.equal(await page.locator('#condensation').isEnabled(),true);
 }
 await page.evaluate(()=>document.fonts.ready);
 if(spec.enlarged)await enlargedText(page);
}
async function enlargedText(page){
 // Measure the normal computed source styles before doubling them. The hidden
 // probe makes the same CSS apply to future captions while their response is held.
 await page.evaluate(()=>{
  const probe=document.createElement('section');probe.id='lab-reference-evidence';probe.hidden=true;
  probe.innerHTML='<h3></h3><p class="lab-reference-role"></p><p class="lab-reference-boundary"></p><figure class="lab-reference-figure"><figcaption><p></p></figcaption></figure><nav class="lab-reference-actions"><a></a></nav>';
  document.getElementById('lab-context').append(probe);
  const selectors=['h3','.lab-reference-role','.lab-reference-boundary','.lab-reference-figure figcaption p','.lab-reference-actions a'];
  const styles=selectors.map(selector=>['#lab-reference-evidence '+selector,parseFloat(getComputedStyle(probe.querySelector(selector)).fontSize)*2]);probe.remove();
  const nodes=[document.body,...document.body.querySelectorAll('*')].filter(node=>node instanceof HTMLElement),fonts=nodes.map(node=>parseFloat(getComputedStyle(node).fontSize));
  nodes.forEach((node,index)=>{node.style.fontSize=fonts[index]*2+'px';});
  const style=document.createElement('style');style.textContent=styles.map(([selector,size])=>selector+'{font-size:'+size+'px!important}').join('\n');document.head.append(style);
 });
}
async function interact(page,kind,{key=true}={}){
 const scene=page.locator('#'+sceneId(kind));await scene.scrollIntoViewIfNeeded();await scene.focus();
 if(key)await page.keyboard.press('ArrowRight');
 await page.waitForFunction(()=>document.getElementById('lab-share').href===location.href);await frames(page);
 assert.equal(await page.evaluate(()=>document.activeElement?.id),sceneId(kind));
}
async function nativeControl(page,control){
 const target=page.locator('#'+control.id);await target.scrollIntoViewIfNeeded();await target.focus();
 const element=await target.evaluate(node=>({tag:node.tagName,type:node.type,value:node.value}));
 assert.equal(element.tag,control.id==='shape'?'SELECT':'INPUT');if(element.tag==='INPUT')assert.equal(element.type,'range');
 assert.notEqual(element.value,control.value,'The trusted key must change the actual control');
 await target.evaluate(node=>{
  window.__atlasNativeControlEvents=[];
  for(const type of ['keydown','input','change'])node.addEventListener(type,event=>{
   const events=window.__atlasNativeControlEvents;if(events.length<8)events.push({type:event.type,key:event.key??null,trusted:event.isTrusted,value:node.value});
  });
 });
 await page.keyboard.press(control.key);
 await page.waitForFunction(({id,value})=>document.getElementById(id).value===value&&window.__atlasNativeControlEvents.some(event=>event.type==='input'&&event.trusted&&event.value===value),{id:control.id,value:control.value});
 await settle(page);
 const events=await page.evaluate(()=>window.__atlasNativeControlEvents);
 assert.ok(events.some(event=>event.type==='keydown'&&event.trusted&&event.key===control.key),'The actual focused control receives the trusted key');
 assert.ok(events.some(event=>event.type==='input'&&event.trusted&&event.value===control.value),'The browser supplies the native input event and literal value');
 assert.equal(await target.inputValue(),control.value);assert.equal(await page.evaluate(()=>document.activeElement?.id),control.id);
 return{...control,events};
}
async function model(page,kind){
 return page.evaluate(async kind=>{
  const ids=kind==='form'?['shape','condensation','azimuth','elevation','distance','quality','sequence-coverage','sequence-rate','sequence-time']:['peak','radius','background','probe-x','probe-y','area','coefficient','travel','offset','threshold','capacity','passage-time','component-time'];
  const state={values:Object.fromEntries(ids.map(id=>[id,document.getElementById(id).value])),motion:document.getElementById(kind==='form'?'motion':'wind-motion').textContent};
  if(kind==='form'){state.dust=document.getElementById('dust').checked;state.sequence=document.getElementById('sequence-enabled').checked;state.stage=document.getElementById('sequence-stage').textContent;}
  else{
   state.passageMotion=document.getElementById('passage-play').textContent;state.componentMotion=document.getElementById('component-play').textContent;
   state.selected=[...document.querySelectorAll('#sampled-values-body tr[aria-current="true"]')].map(row=>row.id);
   const bytes=new TextEncoder().encode(document.getElementById('passage-line').getAttribute('d')??'');state.graph=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(value=>value.toString(16).padStart(2,'0')).join('');
  }
  return state;
 },kind);
}
async function position(page,kind,targetId=sceneId(kind)){
 return page.evaluate(({kind,targetId})=>{
  const node=document.getElementById(kind==='form'?'scene':'wind-field'),r=node.getBoundingClientRect();
  const area=Math.max(0,Math.min(r.right,innerWidth)-Math.max(r.left,0))*Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0));
  const target=document.getElementById(targetId).getBoundingClientRect(),targetArea=Math.max(0,Math.min(target.right,innerWidth)-Math.max(target.left,0))*Math.max(0,Math.min(target.bottom,innerHeight)-Math.max(target.top,0));
  return{rect:[r.left,r.top,r.width,r.height],visible:r.width*r.height>0?area/(r.width*r.height):0,targetId,targetRect:[target.left,target.top,target.width,target.height],targetVisible:target.width*target.height>0?targetArea/(target.width*target.height):0,scrollY,documentY:r.top+scrollY,focus:document.activeElement?.id,url:location.href,history:history.length,scrollCalls:window.__atlasViewportScrollCalls.length};
 },{kind,targetId});
}
async function watch(page,kind,targetId=sceneId(kind)){
 await page.evaluate(({kind,targetId})=>{
  const node=document.getElementById(kind==='form'?'scene':'wind-field'),first=node.getBoundingClientRect(),target=document.getElementById(targetId),firstTarget=target.getBoundingClientRect();let active=true,raf=0;
  const state={samples:0,frames:0,maxDx:0,maxDy:0,minVisible:1,targetMaxDx:0,targetMaxDy:0,targetMinVisible:1,capped:false};
  const visible=r=>{const area=Math.max(0,Math.min(r.right,innerWidth)-Math.max(r.left,0))*Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0));return r.width*r.height>0?area/(r.width*r.height):0;};
  const sample=()=>{const r=node.getBoundingClientRect(),control=target.getBoundingClientRect();state.samples++;state.maxDx=Math.max(state.maxDx,Math.abs(r.left-first.left));state.maxDy=Math.max(state.maxDy,Math.abs(r.top-first.top));state.minVisible=Math.min(state.minVisible,visible(r));state.targetMaxDx=Math.max(state.targetMaxDx,Math.abs(control.left-firstTarget.left));state.targetMaxDy=Math.max(state.targetMaxDy,Math.abs(control.top-firstTarget.top));state.targetMinVisible=Math.min(state.targetMinVisible,visible(control));};
  const observer=new ResizeObserver(()=>{if(active)sample();});observer.observe(node);if(target!==node)observer.observe(target);
  const tick=()=>{if(!active)return;sample();if(++state.frames>=1200){state.capped=true;stop();return;}raf=requestAnimationFrame(tick);};
  function stop(){active=false;cancelAnimationFrame(raf);observer.disconnect();return state;}
  window.__atlasViewportWatch={stop};tick();
 },{kind,targetId});
}
async function stopWatch(page){return page.evaluate(()=>window.__atlasViewportWatch.stop());}
async function reference(page,event){
 const ref=CURRENT_REFERENCES[event];await page.locator('#lab-reference-evidence[data-state="ready"][data-event="'+event+'"]').waitFor();
 const actual=await page.locator('#lab-reference-image').evaluate(image=>({complete:image.complete,hidden:image.hidden,width:image.naturalWidth,height:image.naturalHeight,asset:image.closest('a').getAttribute('href')}));
 assert.deepEqual(actual,{complete:true,hidden:false,width:ref.width,height:ref.height,asset:base+'/'+ref.asset});
 assert.equal(await page.locator('#lab-reference-evidence').getAttribute('data-media-id'),ref.media);
}
function stable(before,after,observed,kind){
 assert.equal(after.focus,before.focus,'Source arrival preserves current keyboard focus');
 assert.equal(after.url,before.url);assert.equal(after.history,before.history);
 for(const index of [0,1,2,3])assert.ok(Math.abs(after.rect[index]-before.rect[index])<=2,'Active scene geometry remains within 2 CSS pixels: '+JSON.stringify({before,after}));
 assert.equal(after.targetId,before.targetId);
 for(const index of [0,1,2,3])assert.ok(Math.abs(after.targetRect[index]-before.targetRect[index])<=2,'The chosen focus target remains within 2 CSS pixels: '+JSON.stringify({before,after}));
 assert.ok(!observed.capped,'Observation reached its finite frame bound');assert.ok(observed.samples>=2);
 assert.ok(observed.maxDx<=2&&observed.maxDy<=2,'Peak active scene movement remains within 2 CSS pixels: '+JSON.stringify(observed));
 assert.ok(observed.targetMaxDx<=2&&observed.targetMaxDy<=2,'Peak focused-control movement remains within 2 CSS pixels: '+JSON.stringify(observed));
 assert.ok(after.targetVisible>=.99&&observed.targetMinVisible>=.99,'The chosen initially visible target remains visible');
 // Native focus may put an external control on screen while the scene is already
 // offscreen. Keep that measured state distinct from crossing a visibility gate.
 if(kind==='form'&&before.visible>=.4)assert.ok(after.visible>=.4&&observed.minVisible>=.4,'Reference arrival does not cross the existing Form visibility threshold');
 if(kind==='form'&&before.targetId===sceneId(kind))assert.ok(before.visible>=.4,'Canvas cases retain their original Form visibility precondition');
 if(kind==='wind'&&before.visible>0)assert.ok(after.visible>0,'An initially visible Wind field remains visible; Form threshold is not assigned to Wind');
}
async function settle(page){await page.waitForFunction(()=>document.getElementById('lab-share').href===location.href);await frames(page);}
async function positive(page,scope,spec,held){
 const targetId=spec.control?.id??sceneId(spec.kind);
 if(spec.control)scope.record.nativeControl=await nativeControl(page,spec.control);else await interact(page,spec.kind);
 const before=await position(page,spec.kind,targetId),expected=await model(page,spec.kind);
 assert.equal(await page.locator('#lab-reference-evidence').getAttribute('data-state'),'loading');assert.equal(before.focus,targetId);assert.ok(before.targetVisible>=.99);
 if(!spec.control)assert.ok(before.visible>=.4,'Existing canvas positive cases retain their visibility precondition');
 scope.record.rendering=await page.evaluate(kind=>({available:document.getElementById(kind==='form'?'scene-failure':'wind-field-failure').hidden}),spec.kind);
 await watch(page,spec.kind,targetId);await held.release();await reference(page,spec.event);await frames(page);
 const after=await position(page,spec.kind,targetId),observed=await stopWatch(page);assert.deepEqual(await model(page,spec.kind),expected,'Reference arrival preserves the chosen model');
 scope.record.geometry={before,after,observed};stable(before,after,observed,spec.kind);
}

// Balanced reference/laboratory pairs. Each lab has both widths and appearances
// at every delay stage. Four cases double source text before any late insertion;
// four use an external native control, retaining eight canvas interaction cases.
const MATRIX=[
 ['el-reno-2013','form',1280,'dark','image',false,{id:'shape',key:'r',value:'rope'}],['el-reno-2013','wind',320,'light','index',true],
 ['joplin-2011','form',320,'light','image',false,{id:'condensation',key:'Home',value:'35'}],['joplin-2011','wind',1280,'dark','index',true,{id:'peak',key:'End',value:'250'}],
 ['blackwell-1955','form',1280,'light','dossier',true],['blackwell-1955','wind',320,'dark','image',false],
 ['tuscaloosa-birmingham-2011','form',320,'dark','dossier',true],['tuscaloosa-birmingham-2011','wind',1280,'light','image',false],
 ['moore-2013','form',1280,'dark','index',false],['moore-2013','wind',320,'light','dossier',false,{id:'peak',key:'Home',value:'10'}],
 ['udall-1955','form',320,'light','index',false],['udall-1955','wind',1280,'dark','dossier',false],
];
for(const[event,kind,width,scheme,phase,enlarged,control]of MATRIX)test('Active laboratory survives delayed '+phase+' '+kind+' '+event+' '+width+' '+scheme+(enlarged?' enlarged':'')+(control?' focused '+control.id:''),{timeout:25000},async t=>{
 const spec={event,kind,width,scheme,phase,enlarged,control};await run(t,spec,async(page,scope)=>{const held=await scope.hold(event,phase);await open(page,spec,held);await positive(page,scope,spec,held);});
});

for(const spec of [{kind:'form',width:320,scheme:'light',event:'el-reno-2013',phase:'image'},{kind:'wind',width:1280,scheme:'dark',event:'moore-2013',phase:'dossier'}])test('Unavailable reference and keyboard retry preserve active '+spec.kind,{timeout:25000},async t=>run(t,spec,async(page,scope)=>{
 const failed=await scope.hold(spec.event,spec.phase,{failure:true});await open(page,spec,failed);await interact(page,spec.kind);const expected=await model(page,spec.kind),before=await position(page,spec.kind);
 await watch(page,spec.kind);await failed.release();await page.locator('#lab-reference-evidence[data-state="unavailable"]').waitFor();await frames(page);
 const after=await position(page,spec.kind),observed=await stopWatch(page);stable(before,after,observed,spec.kind);assert.deepEqual(await model(page,spec.kind),expected);
 const retry=await scope.hold(spec.event,spec.phase);await page.locator('#lab-reference-retry').focus();await page.keyboard.press('Enter');await retry.wait();assert.deepEqual(await model(page,spec.kind),expected);
 await positive(page,scope,spec,retry);
}));

for(const spec of [{kind:'form',width:1280,scheme:'light',event:'el-reno-2013',phase:'index',visitorLimit:true},{kind:'wind',width:320,scheme:'dark',event:'joplin-2011',phase:'image',visitorLimit:true}])test('Actual reference deadline preserves active '+spec.kind,{timeout:35000},async t=>run(t,spec,async(page,scope)=>{
 const held=await scope.hold(spec.event,spec.phase);await open(page,spec);await interact(page,spec.kind);
 held.retire('Declared real source deadline');await page.locator('#lab-event').selectOption(spec.event);await held.wait();
 await interact(page,spec.kind);const before=await position(page,spec.kind),expected=await model(page,spec.kind);
 assert.equal(await page.locator('#lab-reference-evidence').getAttribute('data-state'),'loading');await watch(page,spec.kind);
 await page.locator('#lab-reference-evidence[data-state="unavailable"]').waitFor({timeout:13000});assert.match(await page.locator('#lab-reference-status').textContent(),/too long/);
 await held.release();await frames(page);const after=await position(page,spec.kind),observed=await stopWatch(page);stable(before,after,observed,spec.kind);assert.deepEqual(await model(page,spec.kind),expected);
 scope.record.geometry={before,after,observed};assert.equal(await page.locator('#lab-reference-retry').isVisible(),true);
}));

test('Empty Form reference retires late image and viewport work',{timeout:25000},async t=>{
 const spec={kind:'form',width:1280,scheme:'dark',event:'moore-2013'};await run(t,spec,async(page,scope)=>{
  const held=await scope.hold(spec.event,'image');await open(page,spec,held);await interact(page,spec.kind);const expected=await model(page,spec.kind);held.retire('Explicit empty reference selection');
  await page.locator('#lab-event').selectOption('');await settle(page);const current=await position(page,spec.kind);await held.release();await frames(page);
  assert.equal(await page.locator('#lab-reference-evidence').getAttribute('data-state'),'empty');assert.equal(await page.locator('#lab-reference-evidence').isHidden(),true);assert.equal(await page.locator('#lab-reference-image').count(),0);
  assert.deepEqual(await model(page,spec.kind),expected);assert.equal((await position(page,spec.kind)).scrollCalls,current.scrollCalls,'Retired work does not force an old position');
 });
});
test('Wind reference switch owns its source and ignores late dossier work',{timeout:25000},async t=>{
 const spec={kind:'wind',width:320,scheme:'light',event:'joplin-2011'};await run(t,spec,async(page,scope)=>{
  const held=await scope.hold(spec.event,'dossier');await open(page,spec,held);await interact(page,spec.kind);const expected=await model(page,spec.kind);held.retire('Explicit new reference selection');
  await page.locator('#lab-event').selectOption('el-reno-2013');await reference(page,'el-reno-2013');await settle(page);const current=await position(page,spec.kind);
  await held.release();await frames(page);await reference(page,'el-reno-2013');assert.deepEqual(await model(page,spec.kind),expected);
  const after=await position(page,spec.kind);assert.equal(after.scrollCalls,current.scrollCalls);assert.equal(after.url,current.url);assert.equal(after.history,current.history);
 });
});
test('Visitor wheel scroll retires the previous Form position',{timeout:25000},async t=>{
 const spec={kind:'form',width:1280,scheme:'dark',event:'el-reno-2013'};await run(t,spec,async(page,scope)=>{
  const held=await scope.hold(spec.event,'image');await open(page,spec,held);await interact(page,spec.kind);const initial=await position(page,spec.kind);
  await page.mouse.move(8,8);await page.mouse.wheel(0,180);await page.waitForFunction(value=>Math.abs(scrollY-value)>10,initial.scrollY);await frames(page);
  const current=await position(page,spec.kind),expected=await model(page,spec.kind);await held.release();await reference(page,spec.event);await frames(page);
  const after=await position(page,spec.kind);assert.equal(after.scrollCalls,current.scrollCalls,'Arrival must not undo trusted wheel intent');assert.equal(after.focus,current.focus);assert.deepEqual(await model(page,spec.kind),expected);
 });
});
test('Keyboard focus outside the Wind model retires the previous position',{timeout:25000},async t=>{
 const spec={kind:'wind',width:320,scheme:'light',event:'moore-2013'};await run(t,spec,async(page,scope)=>{
  const held=await scope.hold(spec.event,'image');await open(page,spec,held);await interact(page,spec.kind);await page.keyboard.press('Shift+Tab');
  const focus=await page.evaluate(()=>({tag:document.activeElement.tagName,href:document.activeElement.getAttribute('href'),inside:!!document.activeElement.closest('.study-controls,.scene-footer,.passage')}));
  assert.equal(focus.tag,'A');assert.equal(focus.inside,false);const expected=await model(page,spec.kind),current=await position(page,spec.kind);
  await held.release();await reference(page,spec.event);await frames(page);assert.deepEqual(await model(page,spec.kind),expected);
  assert.deepEqual(await page.evaluate(()=>({tag:document.activeElement.tagName,href:document.activeElement.getAttribute('href'),inside:!!document.activeElement.closest('.study-controls,.scene-footer,.passage')})),focus);
  assert.equal((await position(page,spec.kind)).scrollCalls,current.scrollCalls,'Arrival must not restore the abandoned model position');
 });
});
async function withPointerInspection(page,scope,journey){
 // Observe actual browser input. The observer neither changes its default
 // action nor restores focus, and it retires with this isolated document.
 await page.evaluate(()=>{
  const rows=[],types=['pointerdown','pointerup','focusin','focusout','blur','input','change'];let omitted=0;
  const describe=node=>({id:String(node?.id??'').slice(0,64),tag:String(node?.tagName??'').slice(0,16),notice:!!node?.closest?.('#scene-failure'),modelControl:!!node?.closest?.('#scene,#wind-field,.study-controls,.scene-footer,.passage')});
  const observe=event=>{
   const target=event.target;if(!['scene','condensation'].includes(target?.id)&&!target?.closest?.('#scene-failure'))return;
   if(rows.length>=20){omitted++;return;}
   const pointer=event.type.startsWith('pointer');
   rows.push({type:event.type,trusted:event.isTrusted,target:describe(target),focus:describe(document.activeElement),
    pointerType:pointer?event.pointerType:null,primary:pointer?event.isPrimary:null,button:pointer?event.button:null,
    hit:pointer?describe(document.elementFromPoint(event.clientX,event.clientY)):null,value:typeof target?.value==='string'?target.value.slice(0,32):null});
  };
  const read=()=>({rows,omitted,focus:describe(document.activeElement),insideModel:!!document.activeElement?.closest?.('#scene,#wind-field,.study-controls,.scene-footer,.passage')});
  for(const type of types)document.addEventListener(type,observe,{capture:true,passive:true});
  window.__atlasPointerInspection={read,stop(){for(const type of types)document.removeEventListener(type,observe,true);return read();}};
 });
 let original=null;
 try{return await journey(()=>page.evaluate(()=>window.__atlasPointerInspection.read()));}
 catch(error){original=error;throw error;}
 finally{
  try{scope.record.nativePointer=await page.evaluate(()=>window.__atlasPointerInspection.stop());}
  catch(error){scope.record.pointerObservationError=small(error);if(!original)throw error;}
 }
}
function nativePointer(observed,{id=null,notice=false}={}){
 assert.equal(observed.omitted,0,'Every admitted pointer observation is retained');
 for(const type of ['pointerdown','pointerup'])assert.ok(observed.rows.some(row=>row.type===type&&row.trusted&&row.primary===true&&row.button===0&&row.pointerType==='mouse'&&
  (notice?row.target.notice&&row.hit?.notice&&!row.target.modelControl&&!row.hit?.modelControl:row.target.id===id&&row.hit?.id===id)),
  'Actual trusted '+type+' reaches '+(notice?'the visible failure notice':id)+': '+JSON.stringify(observed));
}

test('A new pointer interaction owns the current Form inspection',{timeout:25000},async t=>{
 const spec={kind:'form',width:320,scheme:'light',event:'blackwell-1955'};await run(t,spec,async(page,scope)=>{
  const held=await scope.hold(spec.event,'dossier');await open(page,spec,held);await interact(page,spec.kind);const first=await model(page,spec.kind);
  const available=await page.locator('#scene-failure').isHidden();scope.record.rendering={available};
  await withPointerInspection(page,scope,async read=>{
   let targetId='scene';
   if(available){
    const box=await page.locator('#scene').boundingBox();assert.ok(box);
    await page.mouse.move(box.x+box.width*.45,box.y+box.height*.5);await page.mouse.down();await page.mouse.move(box.x+box.width*.55,box.y+box.height*.52,{steps:3});await page.mouse.up();await settle(page);
    nativePointer(await read(),{id:'scene'});assert.notEqual((await model(page,spec.kind)).values.azimuth,first.values.azimuth,'The actual canvas drag changes the available orbit');
    scope.record.pointerCapability='Native canvas orbit with available drawing';
   }else{
    // The notice covers an unavailable canvas. Exercise a visible native model
    // control rather than calling a click on that notice a completed orbit.
    targetId='condensation';const control=page.locator('#condensation');await control.scrollIntoViewIfNeeded();
    const box=await control.boundingBox();assert.ok(box);
    await page.mouse.click(box.x+box.width*.25,box.y+box.height*.5);await settle(page);
    const input=await read(),value=await control.inputValue();nativePointer(input,{id:targetId});
    assert.notEqual(value,first.values.condensation,'The actual range click changes the chosen model value');assert.ok(Number(value)>=35&&Number(value)<=100);
    assert.ok(input.rows.some(row=>row.type==='input'&&row.trusted&&row.target.id===targetId&&row.value===value),'The browser supplies the changed native range input');
    assert.equal(input.focus.id,targetId,'The native range interaction keeps its actual focus');
    scope.record.pointerCapability='Native range interaction while drawing is unavailable; no orbit claim';
   }
   const expected=await model(page,spec.kind),before=await position(page,spec.kind,targetId);await watch(page,spec.kind,targetId);await held.release();await reference(page,spec.event);await frames(page);
   const after=await position(page,spec.kind,targetId),observed=await stopWatch(page);stable(before,after,observed,spec.kind);assert.deepEqual(await model(page,spec.kind),expected);scope.record.geometry={before,after,observed};
  });
 });
});

test('An unavailable Form notice click releases the previous model inspection',{timeout:25000},async t=>{
 const spec={kind:'form',width:320,scheme:'light',event:'blackwell-1955'};await run(t,spec,async(page,scope)=>{
  await page.addInitScript(()=>{
   const original=HTMLCanvasElement.prototype.getContext;
   HTMLCanvasElement.prototype.getContext=function(type,...args){return type==='webgl2'?null:Reflect.apply(original,this,[type,...args]);};
  });
  const held=await scope.hold(spec.event,'dossier');await open(page,spec,held);await page.locator('#scene-failure').waitFor({state:'visible'});await interact(page,spec.kind);
  scope.record.rendering={available:false,control:'Declared WebGL2 absence; no native allocation or graphics failure measurement'};
  const expected=await model(page,spec.kind);
  await withPointerInspection(page,scope,async read=>{
   const notice=page.locator('#scene-failure p');await notice.scrollIntoViewIfNeeded();const box=await notice.boundingBox();assert.ok(box);
   await page.mouse.click(box.x+box.width*.5,box.y+box.height*.5);await frames(page);
   const input=await read();nativePointer(input,{notice:true});scope.record.noticeFocus={focus:input.focus,insideModel:input.insideModel};
   assert.deepEqual(await model(page,spec.kind),expected);const current=await position(page,spec.kind);
   await held.release();await reference(page,spec.event);await frames(page);
   const after=await position(page,spec.kind);assert.equal(after.scrollCalls,current.scrollCalls,'Source arrival does not correct the relinquished viewport');
   assert.equal(after.focus,current.focus);assert.equal(after.url,current.url);assert.equal(after.history,current.history);assert.deepEqual(await model(page,spec.kind),expected);
   assert.equal(await page.locator('#scene-failure').isVisible(),true);scope.record.relinquishedInspection={before:current,after};
  });
 });
});
test('Native departure and Back retire old Wind viewport work',{timeout:25000},async t=>{
 const spec={kind:'wind',width:1280,scheme:'dark',event:'moore-2013'};await run(t,spec,async(page,scope)=>{
  const held=await scope.hold(spec.event,'index');await open(page,spec,held);await interact(page,spec.kind);const expected=await model(page,spec.kind),saved=page.url();
  const previousDocument=await page.evaluate(()=>({url:location.href,timeOrigin:performance.timeOrigin})),previousSequence=scope.documentSequence(),article=await scope.hold(spec.event,'article');
  held.retire('Ordinary article navigation; old request drained before document commit');
  const link=page.locator('#lab-reference-links a').first();await link.focus();await page.keyboard.press('Enter');await article.wait();
  const beforeCommit={url:page.url(),frameURL:page.mainFrame().url(),sequence:scope.documentSequence()};
  assert.equal(beforeCommit.url,previousDocument.url);assert.equal(beforeCommit.frameURL,previousDocument.url);assert.equal(beforeCommit.sequence,previousSequence,'The native destination request is held before any document commit');
  scope.record.beforeDocumentCommit={previousDocument,beforeCommit};
  await held.release();scope.record.oldReferenceTerminal=await held.terminal();
  await article.release();await page.waitForURL(base+'/moore.html#damage-and-buildings');scope.record.articleTerminal=await article.terminal();
  assert.equal(scope.record.articleTerminal.terminal,'finished');assert.equal(scope.record.articleTerminal.responseStatus,200);
  // Do not orphan article images by returning while their native work is active.
  await scope.quiet('Article request retirement before Back');scope.record.articleQuietBeforeBack=true;
  await page.goBack();await page.locator('#lab-context[data-experiment-ready="true"]').waitFor();await reference(page,spec.event);await settle(page);
  assert.equal(page.url(),saved);assert.deepEqual(await model(page,spec.kind),expected);
  scope.record.returnedDocument=await page.evaluate(()=>({path:location.pathname,event:document.getElementById('lab-event').value,timeOrigin:performance.timeOrigin}));
  assert.equal(scope.record.returnedDocument.event,spec.event);
 });
});
