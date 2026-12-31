// ==========================================================================
// Financial Innovation and Enterprise — FIE 2023
// Single editable source for the homepage bento showcase and the
// /work/financial-innovation-and-enterprise case-study page.
// Only files from /public/Financial Innovation and Enterprise/ are referenced
// (images and MP4 videos only — no PDF).
// ==========================================================================

const FIE_DIR = '/Financial%20Innovation%20and%20Enterprise';

// --- Asset inventory (filenames verified against the public folder) ---------
export const FIE_ASSETS = {
  // Identity artwork — 1191 x 842
  lockupOnDark: {
    src: `${FIE_DIR}/logo.jpg`,
    width: 1191,
    height: 842,
    alt: 'Financial Innovation and Enterprise Conference lockup — white and gold lettering flanked by gold origami star motifs on a royal blue background'
  },
  logotypeBlue: {
    src: `${FIE_DIR}/FIE-logo.jpg`,
    width: 1191,
    height: 842,
    alt: 'FIE 2023 logotype in white with gold-detailed numerals and origami star motifs on a bright blue field'
  },
  lockupOnWhite: {
    src: `${FIE_DIR}/FIE.jpg`,
    width: 1191,
    height: 842,
    alt: 'Financial Innovation and Enterprise Conference wordmark in navy blue with gold origami stars and the words Insight, Discovery, Impact on white'
  },
  // Campaign graphics
  mainPoster: {
    src: `${FIE_DIR}/FIE-Conference.jpeg`,
    width: 792,
    height: 578,
    alt: 'FIE 2023 conference poster with partner university logos and the theme “Promoting Sustainable Enterprises in Developing and Emerging Economies”'
  },
  dateBanner: {
    src: `${FIE_DIR}/fie23-scaled-1.jpg`,
    width: 2560,
    height: 641,
    alt: 'Wide FIE 2023 conference banner announcing the 14–15 December 2023 dates alongside university partner logos'
  },
  workshopPoster: {
    src: `${FIE_DIR}/479774854_931695449129659_6705752985955062258_n.jpg`,
    width: 526,
    height: 526,
    alt: 'FIE 2023 postgraduate research workshop poster featuring facilitator Professor Samuel Antwi on a bronze background'
  },
  speakerLineup: {
    src: `${FIE_DIR}/480246125_931704879128716_4937993536548048520_n.jpg`,
    width: 1280,
    height: 540,
    alt: 'FIE 2023 speaker lineup graphic with keynote speaker Hon. Abena Osei-Asare, host Professor Abednego Feehi Okoe Amartey and sponsor logos'
  },
  speakersGrid: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.21.04 AM.jpeg`,
    width: 1080,
    height: 1080,
    alt: 'FIE 2023 speakers announcement graphic with nine speaker portraits on a blue background'
  },
  happeningToday: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.21.04 AM (1).jpeg`,
    width: 1080,
    height: 1080,
    alt: 'FIE 2023 event-day graphic reading “it is happening today!” in large gold lettering'
  },
  thankYou: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.21.04 AM (2).jpeg`,
    width: 1080,
    height: 1080,
    alt: 'FIE 2023 closing graphic with “Thank You” set in gold script above partner university logos'
  },
  // Event photography
  groupPhoto: {
    src: '/optimized/fie/group.webp',
    width: 2000,
    height: 1333,
    alt: 'FIE 2023 speakers, dignitaries and organising team posing for a group photograph on the conference stage'
  },
  speakerAtPodium: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.21.04 AM (3).jpeg`,
    width: 1080,
    height: 720,
    alt: 'A speaker in a navy suit addressing delegates from a UPSA-branded podium during FIE 2023'
  },
  podiumAddress: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.21.04 AM (4).jpeg`,
    width: 1080,
    height: 720,
    alt: 'A speaker at the UPSA podium during FIE 2023 with the conference speaker lineup displayed on screens behind him'
  },
  audience: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.21.05 AM.jpeg`,
    width: 1080,
    height: 720,
    alt: 'Students and delegates seated in the auditorium listening attentively during FIE 2023'
  },
  stagePanorama: {
    src: `${FIE_DIR}/WhatsApp Image 2026-09-14 at 3.22.43 AM.jpeg`,
    width: 1080,
    height: 810,
    alt: 'The FIE 2023 main stage at the Kofi Ohene Konadu Auditorium with branded speaker screens, podium and tiered steps'
  },
  // Venue clips, landscape 1024x576
  venueFromAudience: {
    src: '/optimized/fie/venue-1.mp4',
    alt: 'Short clip of the FIE 2023 stage and branded speaker screens filmed from the audience'
  },
  venueWalkthrough: {
    src: '/optimized/fie/venue-2.mp4',
    alt: 'Slow walkthrough of the FIE 2023 auditorium showing the stage, branded speaker screens and tiered seating'
  },
  screenPan: {
    src: '/optimized/fie/venue-3.mp4',
    alt: 'Close pan across the FIE 2023 speaker screens on the main stage'
  }
};

// --- Shared project facts (verified against the campaign artwork) -----------
export const FIE_PROJECT = {
  slug: 'financial-innovation-and-enterprise',
  route: '/work/financial-innovation-and-enterprise',
  title: 'Financial Innovation and Enterprise',
  edition: 'FIE 2023',
  metaLine: 'FIE 2023 · UPSA · Accra, Ghana',
  disciplines: 'Event Identity · Campaign Design · Experiential',
  descriptor: 'A visual campaign and event experience developed for FIE 2023 at UPSA.',
  meta: [
    { label: 'Client', value: 'UPSA' },
    { label: 'Project', value: 'Financial Innovation and Enterprise' },
    { label: 'Year', value: '2023' },
    { label: 'Location', value: 'Accra, Ghana' },
    { label: 'Services', value: 'Event Identity, Campaign Design, Experiential Design' }
  ]
};

// --- Homepage bento configuration --------------------------------------------
// Grid areas refer to the template defined in FeaturedProjectBento.css.
// One identity tile, one auditorium video, two campaign artworks, three
// photographs and one environmental detail — no repeated logo compositions.
export const FIE_BENTO_TILES = [
  {
    id: 'dominant',
    area: 'a',
    type: 'image',
    asset: FIE_ASSETS.lockupOnDark,
    position: 'center',
    dominant: true
  },
  {
    id: 'auditorium-video',
    area: 'b',
    type: 'video',
    asset: FIE_ASSETS.venueWalkthrough,
    poster: FIE_ASSETS.stagePanorama.src,
    position: 'center 42%'
  },
  {
    id: 'speaker-tall',
    area: 'c',
    type: 'image',
    asset: FIE_ASSETS.speakerAtPodium,
    position: '40% 22%',
    parallax: 16
  },
  {
    id: 'main-poster',
    area: 'd',
    type: 'image',
    asset: FIE_ASSETS.mainPoster,
    fit: 'contain',
    position: 'center'
  },
  {
    id: 'photo-band',
    area: 'e',
    type: 'crossfade',
    interval: 5600,
    frames: [
      { ...FIE_ASSETS.groupPhoto, position: 'center 32%' },
      { ...FIE_ASSETS.audience, position: 'center 28%' }
    ],
    parallax: 12
  },
  {
    id: 'stage-detail',
    area: 'f',
    type: 'image',
    asset: FIE_ASSETS.stagePanorama,
    position: 'center 40%'
  },
  {
    id: 'speaker-lineup',
    area: 'g',
    type: 'image',
    asset: FIE_ASSETS.speakerLineup,
    fit: 'contain',
    position: 'center'
  }
];

// --- Case-study page content --------------------------------------------------
// Motion clips are rendered from the original artwork by /motion-source/render.py
const still = (asset, caption, span) => ({ ...asset, caption, span });
const motion = (name, width, height, alt, caption, span) => ({
  src: `/motion/${name}.webp`, video: `/motion/${name}.mp4`, width, height, alt, caption, span
});
const venue = (n, asset, caption, span) => ({
  src: `/optimized/fie/venue-${n}.webp`, video: asset.src, width: 1024, height: 576, alt: asset.alt, caption, span
});

export const FIE_CASE_STUDY = {
  seo: {
    title: 'Financial Innovation and Enterprise 2023 Case Study | Butterfly Effect Concepts',
    description: 'Explore the Financial Innovation and Enterprise 2023 visual identity, campaign design and event experience developed by Butterfly Effect Concepts for UPSA in Accra, Ghana.',
    image: FIE_ASSETS.lockupOnDark.src,
    path: FIE_PROJECT.route,
    keywords: 'FIE 2023, Financial Innovation and Enterprise Conference, UPSA, event identity design Accra, campaign design Ghana, experiential design, Butterfly Effect Concepts'
  },
  schema: { datePublished: '2023', publisher: 'University of Professional Studies, Accra (UPSA)' },
  hero: {
    media: FIE_ASSETS.groupPhoto,
    title: FIE_PROJECT.title,
    descriptor: FIE_PROJECT.descriptor,
    meta: FIE_PROJECT.meta
  },
  sections: [
    {
      type: 'gallery',
      eyebrow: 'The Identity',
      heading: 'Insight, discovery, impact',
      intro: 'Faceted gold stars open around the conference name: growth taking shape. This film is a new motion study built from the original logo.',
      items: [
        motion('fie-logo', 1280, 720, 'FIE logo animation: gold and blue panels sweep across, two gold star clusters spin open and the conference name rises between them', 'Logo film', 'full'),
        still(FIE_ASSETS.lockupOnWhite, 'Conference lockup on white', 'half'),
        still(FIE_ASSETS.logotypeBlue, 'FIE 2023 short logotype', 'half')
      ]
    },
    {
      type: 'overview',
      eyebrow: 'The Brief',
      heading: 'One identity, every touchpoint',
      lead: 'UPSA hosted two days of academics, policymakers and business leaders. The conference needed one visual language that could carry from the first announcement to the auditorium stage, bold enough for a phone screen and composed enough for ministers and vice-chancellors.',
      meta: [
        { label: 'Dates', value: '14–15 December 2023' },
        { label: 'Venue', value: 'Kofi Ohene Konadu Auditorium, UPSA' },
        { label: 'Theme', value: 'Promoting Sustainable Enterprises in Developing and Emerging Economies' },
        { label: 'Partners', value: 'Birmingham City University, University of Sunderland, ISBE' }
      ]
    },
    {
      type: 'palette',
      eyebrow: 'Colour',
      heading: 'Blue for trust, gold for ambition',
      colours: [
        { name: 'Conference Blue', hex: '#1D498A', ink: '#FFFFFF' },
        { name: 'Midnight', hex: '#100E26', ink: '#FFFFFF' },
        { name: 'Star Gold', hex: '#F7B22D', ink: '#0A0A0A' },
        { name: 'White', hex: '#FFFFFF', ink: '#0A0A0A' }
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'The Campaign',
      heading: 'From save the date to thank you',
      intro: 'The original campaign graphics. Three are shown as new motion studies, timed the way they could play on social media.',
      items: [
        still(FIE_ASSETS.dateBanner, 'Conference banner', 'full'),
        motion('fie-speakers', 1080, 1080, 'Animated speakers announcement: nine speaker cards rise into place one after another', 'Speakers announcement', 'half'),
        motion('fie-today', 1080, 1080, 'Animated event-day graphic: gold letters spelling today drop in and bounce', 'Event day', 'half'),
        still(FIE_ASSETS.workshopPoster, 'Postgraduate research workshop', 'half'),
        motion('fie-thanks', 1080, 1080, 'Animated closing graphic: Thank You writes itself in gold script', 'Closing message', 'half'),
        still(FIE_ASSETS.speakerLineup, 'Speaker line-up, as used on the stage screens', 'full')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'The Event',
      heading: 'The identity fills the room',
      intro: 'Backdrops, side screens and podium turned the campaign into a place.',
      items: [
        venue(2, FIE_ASSETS.venueWalkthrough, 'Inside the auditorium', 'full'),
        venue(1, FIE_ASSETS.venueFromAudience, 'The view from the audience', 'half'),
        venue(3, FIE_ASSETS.screenPan, 'Speaker screens on the main stage', 'half'),
        still(FIE_ASSETS.groupPhoto, 'Speakers, dignitaries and the organising team', 'full'),
        still(FIE_ASSETS.speakerAtPodium, 'A session address', 'third'),
        still(FIE_ASSETS.audience, 'Delegates following the sessions', 'third'),
        still(FIE_ASSETS.podiumAddress, 'At the UPSA podium', 'third')
      ]
    }
  ]
};
