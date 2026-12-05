/* 자동 생성: tools/build.py ← data/artists.json. visible:false 항목은 화면에 표시하지 않지만 데이터는 보존한다. */
window.SPHILATZ_DATA = window.SPHILATZ_DATA || {};
window.SPHILATZ_DATA.artists = [
 {
  "id": "spitz",
  "name": "スピッツ",
  "nameEn": "Spitz",
  "nameKo": "스핏츠",
  "status": "active",
  "visible": true,
  "href": "spitz/index.html",
  "channelPolicy": {
   "allowedKinds": [
    "artist",
    "label",
    "topic"
   ],
   "decidedOn": "2026-12-05",
   "history": [
    "STEP 05B: 아티스트 공식 채널만",
    "STEP 05C: 아티스트 공식 채널 + 공식 음반사·레이블 채널",
    "STEP 06A: + Spitz - Topic(레이블 제공 공식 음원) — MV·라이브가 없는 곡에만"
   ],
   "topicRule": "MV·라이브가 없는 곡에만 공식 음원(Topic) 1건. 정규 앨범 수록판(설명의 앨범명 일치)만. 팬·번역·개인·재업로드 영상은 계속 제외"
  },
  "officialChannels": [
   {
    "channelId": "UCEAOVoVVtVBhcn7vLIQIkDA",
    "handle": "@spitzclips",
    "name": "spitzclips",
    "kind": "artist"
   },
   {
    "channelId": "UCl2aT0nRejTCQO_LHZAftBw",
    "handle": "@UniversalMusicJapan",
    "name": "UNIVERSAL MUSIC JAPAN",
    "kind": "label"
   },
   {
    "channelId": "UCa1Dtbauq3vNdm0osXMScuA",
    "handle": "Spitz - Topic",
    "name": "Spitz - Topic",
    "kind": "topic"
   }
  ]
 },
 {
  "id": "mrchildren",
  "name": "Mr.Children",
  "nameKo": "미스터 칠드런",
  "status": "planned",
  "visible": true,
  "channelPolicy": {
   "allowedKinds": [
    "artist",
    "label"
   ],
   "decidedOn": "2026-12-05"
  },
  "officialChannels": []
 },
 {
  "id": "backnumber",
  "name": "back number",
  "nameKo": "백 넘버",
  "status": "planned",
  "visible": true,
  "channelPolicy": {
   "allowedKinds": [
    "artist",
    "label"
   ],
   "decidedOn": "2026-12-05"
  },
  "officialChannels": []
 },
 {
  "id": "aimyon",
  "name": "あいみょん",
  "nameEn": "Aimyon",
  "nameKo": "아이묭",
  "status": "planned",
  "visible": true,
  "channelPolicy": {
   "allowedKinds": [
    "artist",
    "label"
   ],
   "decidedOn": "2026-12-05"
  },
  "officialChannels": []
 },
 {
  "id": "cho-yong-pil",
  "name": "조용필",
  "nameEn": "Cho Yong-pil",
  "status": "archived",
  "visible": false,
  "channelPolicy": {
   "allowedKinds": [
    "artist",
    "label"
   ],
   "decidedOn": "2026-12-05"
  },
  "officialChannels": []
 },
 {
  "id": "the-beatles",
  "name": "The Beatles",
  "status": "archived",
  "visible": false,
  "channelPolicy": {
   "allowedKinds": [
    "artist",
    "label"
   ],
   "decidedOn": "2026-12-05"
  },
  "officialChannels": []
 }
];
window.SPHILATZ_DATA.videoTypes = {"mv": {"label": "공식 MV", "badge": "MV", "play": "공식 MV 재생", "kind": "Music Video", "order": 1}, "live": {"label": "공식 라이브 영상", "badge": "Live", "play": "공식 라이브 영상 재생", "kind": "Live Video", "order": 2}, "audio": {"label": "공식 음원", "badge": "음원", "play": "공식 음원 재생", "kind": "Official Audio", "order": 3}, "lyric": {"label": "공식 Lyric Video", "badge": "Lyric", "play": "공식 Lyric Video 재생", "kind": "Lyric Video", "order": 4}, "other": {"label": "공식 관련 영상", "badge": "영상", "play": "공식 영상 재생", "kind": "Official Video", "order": 5}};
