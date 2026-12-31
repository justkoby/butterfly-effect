// ==========================================================================
// AMACE 2023, YouthConnekt Africa Summit 2021 and Motion Studies case studies.
// Motion clips are rendered by /motion-source/render.py.
// Rendered by ProjectCaseStudyLayout. Event facts (dates, venues, themes) are
// taken from the campaign artwork itself. Images are web-sized copies of the
// files in /public/AMACE 2023 and /public/YouthConnektAfrica.
// ==========================================================================

const media = (dir, file, width, height, alt, caption, span) => ({
  src: `/optimized/${dir}/${file}`, width, height, alt, caption, span
});
const amace = (...args) => media('amace', ...args);
const yca = (...args) => media('youthconnekt', ...args);

const motion = (name, width, height, alt, caption, span) => ({
  src: `/motion/${name}.webp`, video: `/motion/${name}.mp4`, width, height, alt, caption, span
});

const MOTION_ROUTE = '/work/motion-studies';
const MOTION_LINK = { to: MOTION_ROUTE, label: 'Motion Studies' };
const AMACE_ROUTE = '/work/amace-2023';
const YCA_ROUTE = '/work/youthconnekt-africa-summit-2021';
const FIE_LINK = { to: '/work/financial-innovation-and-enterprise', label: 'FIE 2023' };

const AMACE_META = [
  { label: 'Client', value: 'All-Africa Students Union (AASU)' },
  { label: 'Project', value: 'Africa Music, Art & Cultural Exhibition' },
  { label: 'Year', value: '2023' },
  { label: 'Location', value: 'Lusaka, Zambia' },
  { label: 'Services', value: 'Event Identity, Campaign Design, Venue Branding' }
];

export const AMACE_CASE_STUDY = {
  seo: {
    title: 'AMACE 2023 Event Branding Case Study | Butterfly Effect Concepts',
    description: 'Event identity, campaign design and venue branding for the Africa Music, Art & Cultural Exhibition (AMACE 2023) in Lusaka, Zambia, created for the All-Africa Students Union.',
    image: '/optimized/amace/hero.jpg',
    path: AMACE_ROUTE,
    keywords: 'AMACE 2023, Africa Music Art and Cultural Exhibition, All-Africa Students Union, event branding, Lusaka, campaign design, Butterfly Effect Concepts'
  },
  schema: { datePublished: '2023', publisher: 'All-Africa Students Union (AASU)' },
  hero: {
    media: amace('hero.jpg', 1685, 1041, 'Dancers performing outside the AMACE 2023 entrance, framed by a yellow branded welcome arch'),
    title: 'AMACE 2023',
    descriptor: 'A bold, colourful identity for a pan-African celebration of music, art and culture.',
    meta: AMACE_META
  },
  sections: [
    {
      type: 'overview',
      eyebrow: 'Project Overview',
      heading: 'One identity for music, art and culture',
      lead: 'Butterfly Effect Concepts created the branding for the Africa Music, Art & Cultural Exhibition, held by the All-Africa Students Union at the Mulungushi International Conference Centre in Lusaka from 20 to 23 June 2023.',
      meta: AMACE_META
    },
    {
      type: 'gallery',
      eyebrow: 'Motion',
      heading: 'An identity that never sits still',
      intro: 'New motion studies built from the original campaign artwork, showing how the identity could move across screens and social media.',
      items: [
        motion('amace-logo', 1280, 720, 'AMACE 2023 logo animation: colour panels sweep across, paint bursts out and the logo assembles', 'Logo film', 'full'),
        motion('amace-type', 900, 900, 'Scrolling type reading Music, Art, Culture and Lusaka in the campaign colours', 'Type in motion', 'half'),
        motion('amace-skyline', 900, 900, 'The AMACE emblem rises like a sun behind a moving Lusaka skyline', 'Skyline loop', 'half'),
        motion('amace-concert', 1258, 664, 'Animated concert flyer: drums spin into place around Natasha Chansa and the word Music bounces to a beat', 'Animated concert flyer', 'full'),
        motion('amace-register', 1600, 624, 'Animated registration banner: a hand holding a phone rises and a cursor taps the sign-up link', 'Animated registration banner', 'full')
      ]
    },
    {
      type: 'text',
      eyebrow: 'The Context',
      heading: 'From a presidential stage to a live concert',
      paragraphs: [
        'The 2023 theme was “Harnessing the Dividends of the African Creative Industry through Investments in Youth Talents”. The programme moved between formal addresses, interactive sessions and an evening music concert.',
        'The branding had to work for all of it: official enough for an event under the auspices of the President of Zambia, and energetic enough to sell a concert to young people.'
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Visual Identity',
      heading: 'Africa, drawn from its arts',
      intro: 'The mark builds the shape of the continent from a microphone, a mask and a strip of film, set against bursts of paint. Patterned borders and a city skyline carry the same energy across the campaign.',
      items: [
        amace('logo.webp', 1000, 525, 'AMACE 2023 logo: Africa formed from a microphone, a mask and film strip with splashes of colour', 'Event logo', 'half'),
        amace('key-visuals.webp', 1381, 895, 'AMACE 2023 poster beside designs for a registration desk and hanging hall banners', 'Poster, registration and hall banner designs', 'half')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Campaign',
      heading: 'Built to flex across every announcement',
      intro: 'Yellow leads the public campaign, while green and red separate the speaker sessions. The logo, partner strip and patterns hold everything together.',
      items: [
        amace('auspices.webp', 1259, 671, 'AMACE 2023 banner featuring President Hakainde Hichilema with the event theme, dates and venue', 'Lead event banner', 'full'),
        amace('billboard.webp', 1042, 817, 'AMACE 2023 billboard design featuring President Hakainde Hichilema', 'Billboard design', 'half'),
        amace('speakers.webp', 865, 862, 'Four AMACE 2023 speaker graphics in green and red', 'Speaker and session announcements', 'half'),
        amace('concert.webp', 1258, 665, 'All-Africa Music Concert banner announcing Natasha Chansa performing live on 22 June', 'All-Africa Music Concert announcement', 'full'),
        amace('register-light.webp', 1400, 547, 'White AMACE 2023 registration banner with a hand holding a phone', 'Registration banner', 'half'),
        amace('register-yellow.webp', 1280, 499, 'Yellow AMACE 2023 registration banner with a hand holding a phone', 'Registration banner, yellow version', 'half')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Venue Branding',
      heading: 'The campaign, at full scale',
      intro: 'At Mulungushi, the identity greeted delegates at the door and stayed with them through to the main hall.',
      items: [
        amace('rollups.webp', 1600, 1120, 'Two AMACE 2023 roll-up banner designs beside a potted plant', 'Roll-up banner designs', 'full'),
        amace('entrance.webp', 1600, 1067, 'Branded welcome arch around the glass entrance of the conference centre', 'Welcome arch at the entrance', 'half'),
        amace('media-wall.webp', 1400, 1109, 'A guest posing in front of the AMACE 2023 media wall', 'Media wall', 'half')
      ]
    },
    {
      type: 'photography',
      eyebrow: 'At the Event',
      heading: 'Four days in Lusaka',
      photos: [
        amace('panel.webp', 1400, 892, 'Six panellists seated behind an AMACE 2023 table banner beneath the main backdrop', 'A panel session in the main hall'),
        amace('main-hall.webp', 1000, 616, 'The main hall with the AMACE 2023 backdrop above the high table and cameras in front', 'The backdrop and table banner in the main hall'),
        amace('kora.webp', 1311, 1011, 'A kora player performing beside delegates waving flags', 'A kora performance'),
        amace('dignitaries.webp', 1000, 656, 'Guests standing at the high table in front of the AMACE 2023 backdrop', 'Guests at the high table'),
        amace('drummers.webp', 1600, 1067, 'Close view of hands playing wooden drums, with kente-patterned tops', 'Drummers welcoming guests'),
        amace('performer.webp', 1000, 696, 'A performer in beads and a red headdress speaking into a microphone among the audience', 'A performer in the audience'),
        amace('panellists.webp', 1400, 950, 'Six women standing together in front of the AMACE 2023 branding', 'Panellists after their session')
      ]
    },
    {
      type: 'reflection',
      eyebrow: 'Project Reflection',
      heading: 'One idea, many voices',
      paragraphs: [
        'AMACE 2023 brought officials, speakers, artists and students into one campaign. A single strong mark and a flexible set of colours and patterns let each announcement have its own character and still belong to the same event.'
      ]
    },
    {
      type: 'related',
      heading: 'More summits and conferences',
      links: [{ to: YCA_ROUTE, label: 'YouthConnekt Africa Summit' }, FIE_LINK, MOTION_LINK]
    }
  ]
};

const YCA_META = [
  { label: 'Event', value: 'YouthConnekt Africa Summit 2021' },
  { label: 'Dates', value: '20–22 October 2021' },
  { label: 'Location', value: 'Accra, Ghana' },
  { label: 'Services', value: 'Event Branding, Campaign Design, Stationery' }
];

export const YOUTHCONNEKT_CASE_STUDY = {
  seo: {
    title: 'YouthConnekt Africa Summit 2021 Case Study | Butterfly Effect Concepts',
    description: 'Event branding, campaign graphics and stationery for the YouthConnekt Africa Summit 2021, held at the International Conference Centre in Accra, Ghana.',
    image: '/optimized/youthconnekt/hero.jpg',
    path: YCA_ROUTE,
    keywords: 'YouthConnekt Africa Summit 2021, event branding Accra, summit branding Ghana, campaign design, Butterfly Effect Concepts'
  },
  schema: { datePublished: '2021' },
  hero: {
    media: yca('hero.jpg', 1800, 1350, 'Photographers in front of the YouthConnekt Africa Summit stage with branded screens and backdrops'),
    title: 'YouthConnekt Africa Summit 2021',
    descriptor: 'Summit branding that carried one visual language from the first countdown post to the main stage.',
    meta: YCA_META
  },
  sections: [
    {
      type: 'overview',
      eyebrow: 'Project Overview',
      heading: 'A continental summit, hosted in Accra',
      lead: 'Butterfly Effect Concepts created the branding for the 2021 YouthConnekt Africa Summit, held at the International Conference Centre in Accra under the theme “Africa Beyond Aid: Positioning the Youth for the Post COVID Economy and AfCFTA Opportunities”.',
      meta: YCA_META
    },
    {
      type: 'gallery',
      eyebrow: 'Motion',
      heading: 'The symbols come alive',
      intro: 'A new motion study built from the original summit artwork.',
      items: [
        motion('youthconnekt', 1280, 720, 'YouthConnekt Africa Summit logo assembling between two moving bands of symbols', 'Logo film', 'full')
      ]
    },
    {
      type: 'text',
      eyebrow: 'Creative Direction',
      heading: 'African symbols, modern structure',
      paragraphs: [
        'A diagonal band of Adinkra-style symbols in orange and green runs through the whole system. It frames invitations, edges the letterhead and rises up the stage panels, giving the summit a clear sense of place.',
        'Light geometric backgrounds keep the layouts clean, leaving room for portraits, dates and a long row of government and development partners.'
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Campaign',
      heading: 'Counting down to the summit',
      intro: 'Announcements introduced the hosts and speakers, while countdown posters used Accra landmarks to build anticipation.',
      items: [
        yca('billboard.webp', 1262, 890, 'Summit billboard design with portraits of President Nana Addo Dankwa Akufo-Addo and President Paul Kagame', 'Billboard design', 'full'),
        yca('presidents.webp', 1080, 1080, 'Summit flyer with portraits of the Presidents of Ghana and Rwanda', 'Summit announcement', 'half'),
        yca('speaker.webp', 600, 599, 'Speaker flyer for Ms Oulie Keita, Executive Director of YouthConnekt Africa Hub', 'Speaker announcement', 'half'),
        yca('countdown-14.webp', 447, 447, 'Green countdown poster reading 14 days to go', 'Countdown, 14 days', 'third'),
        yca('countdown-07.webp', 447, 447, 'White countdown poster reading 07 days to go', 'Countdown, 7 days', 'third'),
        yca('livestream.webp', 304, 295, 'Livestream graphic with a QR code for joining the summit virtually', 'Livestream invitation', 'third')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Stationery & Print',
      heading: 'Details that match the occasion',
      intro: 'The same band of symbols carries through to official documents, the dinner invitation and volunteer wear.',
      items: [
        yca('stationery.webp', 1262, 670, 'Summit stationery set with letterhead, envelope, folder and cards', 'Stationery design', 'full'),
        yca('dinner.webp', 605, 295, 'Invitation to the summit dinner on 21 October 2021', 'Dinner invitation', 'half'),
        yca('tshirt.webp', 335, 295, 'White volunteer T-shirt with a vertical band of symbols', 'Volunteer T-shirt design', 'half')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'At the Event',
      heading: 'On the main stage',
      items: [
        yca('stage.webp', 1080, 720, 'Two people at the branded summit podium with large YouthConnekt screens behind them', 'The branded podium, screens and backdrop', 'half'),
        yca('minister.webp', 1080, 719, 'A woman speaking at the summit podium while a man beside her raises both arms', 'An address from the summit podium', 'half')
      ]
    },
    {
      type: 'reflection',
      eyebrow: 'Project Reflection',
      heading: 'Consistent at every size',
      paragraphs: [
        'From a social post to a conference stage, the summit always looked like itself. One recognisable pattern and a disciplined palette kept a large, multi-partner event clear and unmistakably African.'
      ]
    },
    {
      type: 'related',
      heading: 'More summits and conferences',
      links: [{ to: AMACE_ROUTE, label: 'AMACE 2023' }, FIE_LINK, MOTION_LINK]
    }
  ]
};

const MOTION_META = [
  { label: 'Studio', value: 'Butterfly Effect Concepts' },
  { label: 'Project', value: 'Logo and flyer animation' },
  { label: 'Services', value: 'Motion Design, Logo Animation, Social Media Motion' }
];

export const MOTION_CASE_STUDY = {
  seo: {
    title: 'Motion Studies: Logos and Flyers in Motion | Butterfly Effect Concepts',
    description: 'Logo animations and animated flyers by Butterfly Effect Concepts, a creative design studio in Accra, Ghana.',
    image: '/motion/grasag.webp',
    path: MOTION_ROUTE,
    keywords: 'logo animation Accra, animated flyers Ghana, motion design, social media motion graphics, Butterfly Effect Concepts'
  },
  schema: { datePublished: '2026', publisher: 'Butterfly Effect Concepts' },
  hero: {
    media: motion('amace-type', 900, 900, 'Bold scrolling type in bright campaign colours'),
    title: 'Motion Studies',
    descriptor: 'Logos and flyers from our archive, brought to life for screens and social media.',
    meta: MOTION_META
  },
  sections: [
    {
      type: 'gallery',
      eyebrow: 'Logo Animation',
      heading: 'Every mark has a story to tell',
      intro: 'Each animation starts with the idea behind the logo: a drop of water, a shared meal, a growing family, a continent of young people.',
      items: [
        motion('stillwaters', 1280, 720, 'A drop falls, ripples spread and the Stillwaters logo draws itself', 'Stillwaters', 'half'),
        motion('kravinz', 1280, 720, 'A plate, fork, spoon, chef hat and steaming bowl assemble into the Dine with Kravinz logo', 'Dine with Kravinz', 'half'),
        motion('ododoc', 1280, 720, 'A gold brush circle draws around three rising figures to form the Ɔdodoɔ ‘Na Foundation logo', 'Ɔdodoɔ ‘Na Foundation', 'half'),
        motion('asys', 1280, 720, 'Rows of symbols slide in below the ASYS 2021 logo as it assembles', 'ASYS 2021, 10th Africa Students and Youth Summit', 'half')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Animated Flyers',
      heading: 'Flyers that stop the scroll',
      intro: 'The same finished designs, timed so the message lands in the first few seconds.',
      items: [
        motion('grasag', 1000, 1000, 'Light sweeps over a gold trophy as the Corporate Dinner and Awards title appears', 'GRASAG-UPSA Corporate Dinner & Awards', 'half'),
        motion('teranga', 1000, 1000, 'A tray of food spins in as Bolt Food and Glovo pop onto an orange flyer', 'Teranga on Bolt Food & Glovo', 'half')
      ]
    },
    {
      type: 'gallery',
      eyebrow: 'Event Campaigns',
      heading: 'Part of a bigger system',
      items: [
        motion('amace-logo', 1280, 720, 'AMACE 2023 logo animation with colour panels and bursts of paint', 'AMACE 2023', 'half'),
        motion('youthconnekt', 1280, 720, 'YouthConnekt Africa Summit logo assembling between moving bands of symbols', 'YouthConnekt Africa Summit 2021', 'half')
      ]
    },
    {
      type: 'related',
      heading: 'See the full campaigns',
      links: [{ to: AMACE_ROUTE, label: 'AMACE 2023' }, { to: YCA_ROUTE, label: 'YouthConnekt Africa Summit' }]
    }
  ]
};
