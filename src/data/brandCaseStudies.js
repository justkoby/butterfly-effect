// ==========================================================================
// Retail, food, health and institutional case studies, rendered by
// ProjectCaseStudyLayout. Dates, venues and themes come from the artwork.
// Clips are rendered by /motion-source/render.py or are web copies of the
// finished campaign films (silent, 720px wide).
// ==========================================================================

const art = (name, width, height, alt, caption, span) => ({
  src: `/optimized/retail/${name}.webp`, width, height, alt, caption, span
});
const clip = (name, width, height, alt, caption, span) => ({
  src: `/motion/${name}.webp`, video: `/motion/${name}.mp4`, width, height, alt, caption, span
});
const site = (name, alt, caption) => ({
  src: `/optimized/sites/${name}.webp`, width: SITE[name][0], height: SITE[name][1], alt, caption, span: 'full'
});
const SITE = {
  'the-jeans-shop-gh': [1440, 720],
  'the-bag-shop-gh': [1440, 810],
  'democrat-union-of-africa': [1440, 810],
  'grasag-upsa': [1440, 810]
};

const study = ({ path, title, seoTitle, descriptor, description, image, keywords, year, meta, hero, sections, links }) => ({
  path,
  seo: { title: `${seoTitle} | Butterfly Effect Concepts`, description, image, path, keywords: `${keywords}, Butterfly Effect Concepts` },
  schema: { datePublished: year, publisher: meta[0].value },
  hero: { media: hero, title, descriptor, meta },
  sections: [...sections, { type: 'related', heading: 'Keep exploring', links }]
});

const JEANS = { to: '/work/the-jeans-shop-gh', label: 'The Jeans Shop GH' };
const BAG = { to: '/work/the-bag-shop-gh', label: 'The Bag Shop GH' };
const KRAVINZ = { to: '/work/kravinz-catering', label: 'Kravinz Catering' };
const STABLE = { to: '/work/stable-plus', label: 'Stable Plus' };
const GRASAG = { to: '/work/grasag-upsa', label: 'GRASAG-UPSA' };
const DUA = { to: '/work/democrat-union-of-africa', label: 'Democrat Union of Africa' };

export const BRAND_CASE_STUDIES = [
  study({
    path: JEANS.to,
    title: 'The Jeans Shop GH',
    seoTitle: 'The Jeans Shop GH Campaign Design and Website',
    descriptor: 'Bold sale campaigns, social media design and an online store for a Ghanaian denim brand.',
    description: 'Sale campaigns, animated flyers, social media design and website for The Jeans Shop GH, a fashion retailer in Ghana.',
    image: '/motion/jeans-anniversary.webp',
    keywords: 'The Jeans Shop GH, fashion flyer design Ghana, animated flyers, retail campaign design, e-commerce website Accra',
    year: '2023',
    meta: [
      { label: 'Client', value: 'The Jeans Shop GH' },
      { label: 'Sector', value: 'Fashion retail' },
      { label: 'Years', value: '2021 to 2023' },
      { label: 'Services', value: 'Campaign Design, Social Media, Motion, Website' }
    ],
    hero: art('jeans-hero', 1060, 680, 'The Jeans Shop GH logo on an orange leather patch stitched to light denim'),
    sections: [
      {
        type: 'gallery',
        eyebrow: 'Motion',
        heading: 'Flyers that move like the product',
        intro: 'New motion studies built from the original flyers: a ticket that tears, a box that bursts open, a shop sign that swings.',
        items: [
          clip('jeans-anniversary', 1080, 1080, 'A green anniversary sale ticket flies in and tears along its edge beside two women in coloured jeans', '4 Year Anniversary Sale', 'half'),
          clip('jeans-clearance', 1080, 1080, 'A gift box opens to reveal a stack of jeans and the words Clearance Sale', 'Clearance Sale', 'half'),
          clip('jeans-break', 1080, 1080, 'A red sign reading Sorry, we are on a break swings from a pin on dark denim', 'Break notice', 'half'),
          art('jeans-right', 583, 930, 'Pink poster reading Find the right jeans, with two women in red and green jeans', 'Find the Right Jeans', 'half')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Sale Campaigns',
        heading: 'Loud where it counts',
        intro: 'Strong colour, one clear offer, and denim always front and centre.',
        items: [
          art('jeans-january', 1500, 1500, 'Clearance sale flyer with a woman in denim dungarees and 50% off in gold balloon numbers', 'January clearance', 'half'),
          art('jeans-january-red', 1500, 1500, 'Red clearance sale flyer with a gold ribbon and a woman in red jeans', 'January clearance, second design', 'half'),
          art('jeans-super-sale', 1500, 1500, 'Super sale flyer with two women beside a red and yellow speech bubble', 'Super Sale', 'half'),
          art('jeans-website', 1500, 1500, 'Flyer announcing online ordering, with two women circled by a ribbon of gold light', 'Website launch', 'half')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Community',
        heading: 'Celebrating 300,000 followers',
        items: [
          art('jeans-300k', 1500, 1500, 'Thank you flyer with 300K in gold balloons and two women in red and green jeans', 'Thank you, 300K', 'half'),
          art('jeans-300k-solo', 1500, 1500, 'Thank you flyer with 300K in gold balloons and a woman in blue jeans', 'Thank you, 300K, second design', 'half')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Everyday Notices',
        heading: 'Even the small posts stay on brand',
        items: [
          art('jeans-closed', 1500, 1500, 'Closing notice with a leather brand patch on light denim', 'Holiday closing', 'third'),
          art('jeans-notice', 1500, 1500, 'Break notice in gold lettering on dark blue with two women in jeans', 'Break notice', 'third'),
          art('jeans-hiring', 1500, 1500, 'We are hiring flyer with folded jeans on a white background', 'Recruitment', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Website',
        heading: 'From the feed to the checkout',
        intro: 'The online store carries the same confident style through to browsing and buying.',
        items: [site('the-jeans-shop-gh', 'The Jeans Shop GH website home page', 'thejeansshopgh.com')]
      }
    ],
    links: [{ href: 'https://www.thejeansshopgh.com/', label: 'Visit the website' }, BAG, KRAVINZ]
  }),

  study({
    path: BAG.to,
    title: 'The Bag Shop GH',
    seoTitle: 'The Big December Campaign for The Bag Shop GH',
    descriptor: 'The Big December: a three-phase Christmas sale told through film, flyers and an online store.',
    description: 'Christmas campaign film, flyers, motion design and website for The Bag Shop GH in Accra.',
    image: '/motion/bag-december.webp',
    keywords: 'The Bag Shop GH, Christmas campaign design Ghana, social media reel, fashion accessories website, motion design Accra',
    year: '2026',
    meta: [
      { label: 'Client', value: 'The Bag Shop GH' },
      { label: 'Campaign', value: 'The Big December' },
      { label: 'Year', value: '2026' },
      { label: 'Location', value: 'Accra, Ghana' },
      { label: 'Services', value: 'Packaging, Campaign Design, Film, Website' }
    ],
    hero: art('bag-hero', 1080, 996, 'A woman in a Santa suit pulls back a giant red velvet curtain'),
    sections: [
      {
        type: 'gallery',
        eyebrow: 'Packaging',
        heading: 'A bag for the bags',
        intro: 'Carrier bags in the brand’s signature pink, with the logo’s hat-wearing figure enlarged at the corner.',
        items: [
          art('bag-carrier-pink', 1271, 1237, 'Pink carrier bag with The Bag Shop GH logo and white rope handles', 'Signature pink', 'half'),
          art('bag-carrier-white', 1271, 1237, 'White carrier bag with The Bag Shop GH logo and pink sides', 'Reversed in white', 'half')
        ]
      },
      {
        type: 'text',
        eyebrow: 'The Campaign Idea',
        heading: 'Three phases, one beautiful Christmas',
        paragraphs: [
          'The sale ran in three parts: walk-in days, a website-only sale, then everyday offers. Each phase needed its own message without losing the festive feel.',
          'The brand’s own white boxes became the main character. Stacked and overlapped, the gaps between them draw a Christmas tree.'
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Campaign',
        heading: 'The Big December',
        items: [
          clip('bag-reel', 1080, 1920, 'Campaign film with the shop owner, stacked gift boxes, sale dates and handbags', 'Campaign film', 'third'),
          clip('bag-december', 1080, 1080, 'White gift boxes slide together so the red space between them forms a Christmas tree', 'Launch flyer in motion', 'third'),
          art('bag-flyer-2', 1080, 1080, 'Flyer listing the three sale phases on a red velvet curtain pulled by a woman in a Santa suit', 'Three-phase guide', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Website',
        heading: 'The shop that never closes',
        intro: 'An online store that puts the bags first, with room for each one to be admired.',
        items: [site('the-bag-shop-gh', 'The Bag Shop GH website home page', 'thebagshopgh.com')]
      }
    ],
    links: [{ href: 'https://www.thebagshopgh.com/', label: 'Visit the website' }, JEANS, KRAVINZ]
  }),

  study({
    path: KRAVINZ.to,
    title: 'Kravinz Catering',
    seoTitle: 'Dine with Kravinz Event Identity and Festive Films',
    descriptor: 'An event identity you can almost taste, plus festive films for a growing catering brand.',
    description: 'Dine with Kravinz logo, tickets, menus and flyers, with festive campaign films for Kravinz Catering in Ghana.',
    image: '/motion/kravinz-event.webp',
    keywords: 'Kravinz Catering, Dine with Kravinz, food event branding Ghana, catering flyer design, logo animation',
    year: '2023',
    meta: [
      { label: 'Client', value: 'Kravinz Catering' },
      { label: 'Project', value: 'Dine with Kravinz and festive campaigns' },
      { label: 'Years', value: '2022 to 2026' },
      { label: 'Services', value: 'Event Identity, Print, Motion, Film' }
    ],
    hero: clip('kravinz', 1280, 720, 'The Dine with Kravinz logo above a steaming bowl of food'),
    sections: [
      {
        type: 'gallery',
        eyebrow: 'The Identity',
        heading: 'A plate, a smile and a chef’s hat',
        intro: 'The Dine with Kravinz mark sets the table in a single image. In motion, each piece takes its place.',
        items: [
          clip('kravinz', 1280, 720, 'A plate, fork, spoon, chef hat and steaming bowl assemble into the Dine with Kravinz logo', 'Logo film', 'full'),
          clip('kravinz-event', 1080, 1080, 'The logo assembles above platters of food for the second edition of Dine with Kravinz', 'Second edition flyer in motion', 'third'),
          art('kravinz-first', 1500, 1500, 'First edition flyer with a red carpet and platters of food', 'First edition flyer', 'third'),
          art('kravinz-menu', 1500, 1500, 'Second edition menu flyer listing Ghanaian dishes on a red and orange background', 'Menu', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'On the Day',
        heading: 'From ticket to T-shirt',
        items: [
          art('kravinz-ticket', 1500, 1500, 'Two orange and black event tickets with a tear-off stub and QR code', 'Event tickets', 'half'),
          art('kravinz-tshirt', 1500, 1406, 'Black T-shirt with the orange Dine with Kravinz logo and a food illustration', 'Team T-shirt', 'half')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Festive Films',
        heading: 'From cravings to memories',
        intro: 'Seasonal greetings built around real food, real guests and one memorable idea each.',
        items: [
          clip('kravinz-new-year', 1080, 1920, 'A kebab skewer sweeps across a dial from 2026 to 2027 over scenes of guests and food', 'New Year 2027', 'third'),
          clip('kravinz-christmas', 1080, 1350, 'Christmas greeting with pinned photos of food and guests, ending on Merry Christmas', 'Christmas 2026', 'third'),
          art('kravinz-thanks', 1500, 1500, 'Thank you flyer with gold confetti after the first edition', 'First edition thank you', 'third')
        ]
      }
    ],
    links: [BAG, STABLE, { to: '/work/motion-studies', label: 'Motion Studies' }]
  }),

  study({
    path: STABLE.to,
    title: 'Stable Plus',
    seoTitle: 'Stable Plus Healthcare and Pharmacy Campaigns',
    descriptor: 'Warm, clear health campaigns for a pharmacy and kidney centre in Madina.',
    description: 'Campaign films, health tips and social media design for Stable Plus Pharmacy and Stable Plus Healthcare in Madina, Accra.',
    image: '/motion/stable-pharmacy.webp',
    keywords: 'Stable Plus Pharmacy, Stable Plus Healthcare, healthcare social media Ghana, pharmacy campaign, health video design Accra',
    year: '2026',
    meta: [
      { label: 'Client', value: 'Stable Plus Healthcare' },
      { label: 'Sector', value: 'Pharmacy and kidney care' },
      { label: 'Year', value: '2026' },
      { label: 'Location', value: 'Madina, Accra' },
      { label: 'Services', value: 'Campaign Films, Social Media Design' }
    ],
    hero: art('stable-hero', 1254, 1254, 'Gloved hands in blue and green arranged in the shape of a Christmas tree'),
    sections: [
      {
        type: 'gallery',
        eyebrow: 'New Year and Christmas',
        heading: 'Everyday tools, told as stories',
        intro: 'A capsule twists into a new year. A stethoscope becomes a dial. Gloved hands build a tree.',
        items: [
          clip('stable-pharmacy', 1080, 1920, 'A blue capsule reading 2026 twists open and becomes 2027 in green', 'New Year 2027, Pharmacy', 'third'),
          clip('stable-healthcare', 1080, 1920, 'A stethoscope sweeps across a dial from 2026 to 2027 over scenes from the kidney centre', 'New Year 2027, Healthcare', 'third'),
          clip('stable-december', 1080, 1920, 'Gloved hands reach in from both sides to form a Christmas tree', 'Hello December', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Health Tips and Greetings',
        heading: 'Helpful first, promotional second',
        items: [
          clip('stable-harmattan', 1080, 1920, 'A woman checks her keys, water, lip balm and mask before leaving home in the harmattan', 'Harmattan Check, episode 1', 'third'),
          clip('stable-christmas', 1080, 1350, 'Green and gold Christmas greeting with photos of staff and patients', 'Christmas greeting', 'third'),
          art('stable-farmers', 1080, 1080, 'Happy Farmers Day flyer with three smiling farmers and a basket of vegetables', 'Farmers’ Day', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Community',
        heading: 'Care beyond the counter',
        items: [
          art('stable-kidney', 1500, 1500, 'Free health screening flyer with a family framed by a heart', 'World Kidney Month screening', 'third'),
          clip('stable-independence', 720, 900, 'Three health workers raise a waving Ghana flag', 'Independence Day', 'third'),
          art('stable-hiring', 1080, 1080, 'We are hiring flyer for a pharmacist with a smiling woman in a white coat', 'Pharmacist vacancy', 'third')
        ]
      }
    ],
    links: [KRAVINZ, GRASAG, { to: '/work/motion-studies', label: 'Motion Studies' }]
  }),

  study({
    path: GRASAG.to,
    title: 'GRASAG-UPSA',
    seoTitle: 'GRASAG-UPSA Branding, Report and Website',
    descriptor: 'One navy and gold system for a graduate association: print, publications, events and web.',
    description: 'Branding, notepad, impact report, awards night campaign and website for the Graduate Students Association of Ghana at UPSA, Accra.',
    image: '/motion/grasag-pattern.webp',
    keywords: 'GRASAG-UPSA, student association branding Ghana, impact report design, awards night campaign, UPSA',
    year: '2026',
    meta: [
      { label: 'Client', value: 'GRASAG-UPSA' },
      { label: 'Project', value: 'Brand applications and campaigns' },
      { label: 'Year', value: '2026' },
      { label: 'Location', value: 'Accra, Ghana' },
      { label: 'Services', value: 'Branding, Editorial Design, Motion, Website' }
    ],
    hero: clip('grasag-awards', 1080, 1350, 'Curtains open on a gold trophy for the Fundraising Dinner and Awards Night'),
    sections: [
      {
        type: 'gallery',
        eyebrow: 'Brand System',
        heading: 'A symbol that builds a community',
        intro: 'The association’s gold emblem repeats inside a honeycomb: many members, one structure.',
        items: [
          clip('grasag-pattern', 900, 1262, 'Gold hexagons fill a navy cover, each holding the association emblem', 'Notepad cover in motion', 'half'),
          art('grasag-notepad', 900, 1262, 'Navy notepad cover with a honeycomb of gold emblems and the year 2026', 'A5 notepad', 'half'),
          art('grasag-lockup', 1200, 440, 'GRASAG-UPSA shield and seal beside the association name', 'Combined logo', 'full')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Awards Nights',
        heading: 'Setting the stage',
        intro: 'A film and three posters build anticipation for the Fundraising Dinner and Awards Night, alongside the earlier leavers’ dinner.',
        items: [
          clip('grasag-awards', 1080, 1350, 'Glasses meet, curtains open and a gold trophy rises onto the stage', 'Teaser film', 'half'),
          art('grasag-stage', 1080, 1350, 'Poster with a gold trophy on a navy stage', 'Trophy poster', 'half'),
          art('grasag-coming', 1080, 1350, 'Poster with a hand holding a gold card reading Something big is coming', 'Teaser poster', 'third'),
          art('grasag-amber', 1080, 1350, 'Poster with gold lettering and a crown-shaped trophy in amber light', 'Amber poster', 'third'),
          clip('grasag', 1000, 1000, 'Light sweeps over a gold trophy as the Corporate Dinner and Awards title appears', 'Leavers’ Corporate Dinner & Awards', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Events and Print',
        heading: 'Big ideas, clearly announced',
        items: [
          art('grasag-creative', 1500, 1500, 'Creative Economy in Ghana lecture flyer with four people inside a map of Ghana', 'Dean’s Public Lecture: Creative Economy', 'half'),
          art('grasag-diplomacy', 1200, 1500, 'Business Diplomacy lecture flyer with trade routes linking Africa to the world', 'Dean’s Public Lecture: Business Diplomacy', 'half'),
          art('grasag-leavers', 1080, 1350, 'Corporate Dinner and Awards flyer with a gold trophy and a glass of wine on a tray', 'Leavers’ dinner, navy version', 'half'),
          art('grasag-banner', 680, 1500, 'Pull-up banner listing six focus areas above a sketch of a campus building', 'Pull-up banner', 'half')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Publication',
        heading: 'First Semester Impact Report',
        intro: 'Five months of work made easy to scan, with clear numbers, sections and photography.',
        items: [
          art('grasag-report-cover', 1000, 1415, 'Impact report cover in navy and gold', 'Cover', 'third'),
          art('grasag-report-inside', 1000, 1415, 'Contents page with a group photograph', 'Contents', 'third'),
          art('grasag-report-glance', 1000, 1415, 'Impact at a glance page with large figures', 'Impact at a glance', 'third'),
          art('grasag-report-research', 1000, 1415, 'Academic and research support page', 'Research support', 'third'),
          art('grasag-report-leadership', 1000, 1415, 'Leadership and professional growth page', 'Leadership', 'third'),
          art('grasag-report-digital', 1000, 1415, 'Digital transformation page showing the website on a laptop', 'Digital access', 'third')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Website',
        heading: 'A digital home for graduate students',
        items: [site('grasag-upsa', 'GRASAG-UPSA website home page', 'grasag.upsa.edu.gh')]
      }
    ],
    links: [{ href: 'https://grasag.upsa.edu.gh/', label: 'Visit the website' }, DUA, { to: '/work/aasu-2025-annual-report', label: 'AASU 2025 Report' }]
  }),

  study({
    path: DUA.to,
    title: 'Democrat Union of Africa',
    seoTitle: 'Democrat Union of Africa Conference Identity and Website',
    descriptor: 'Conference identities and a website for a continental alliance of political parties.',
    description: 'DUA Forum 2025 and Women’s Conference 2026 identities, campaign design and website for the Democrat Union of Africa.',
    image: '/motion/dua-forum.webp',
    keywords: 'Democrat Union of Africa, DUA Forum 2025, DUA Women’s Conference 2026, conference branding Africa, political organisation website',
    year: '2026',
    meta: [
      { label: 'Client', value: 'Democrat Union of Africa' },
      { label: 'Projects', value: 'DUA Forum 2025, Women’s Conference 2026' },
      { label: 'Locations', value: 'Nairobi, Kenya and Windhoek, Namibia' },
      { label: 'Services', value: 'Event Identity, Motion, Website' }
    ],
    hero: art('dua-group', 1500, 1000, 'Delegates of the Democrat Union of Africa in a group photograph in a formal hall'),
    sections: [
      {
        type: 'gallery',
        eyebrow: 'Event Identity',
        heading: 'One emblem, a new host each year',
        intro: 'The blue roundel stays constant. The host nation’s flag flows across it, so each event belongs to the union and to its city.',
        items: [
          clip('dua-forum', 1280, 720, 'A blue emblem with a lectern forms as the Kenyan flag ripples across it, followed by DUA Forum 2025', 'DUA Forum 2025, Nairobi', 'full'),
          clip('dua-conference', 1280, 720, 'Rings in Namibian flag colours open onto the Women’s Conference 2026 title', 'Women’s Conference 2026, Windhoek', 'full')
        ]
      },
      {
        type: 'gallery',
        eyebrow: 'Campaign',
        heading: 'Save the date',
        items: [art('dua-save-the-date', 1500, 992, 'Save the Date banner for October 2025 with the DUA Forum emblem and Nairobi skyline', 'DUA Forum 2025 website banner', 'full')]
      },
      {
        type: 'gallery',
        eyebrow: 'Website',
        heading: 'A clear voice online',
        intro: 'Bold headlines and deep blue give the alliance a confident home for its members, news and events.',
        items: [site('democrat-union-of-africa', 'Democrat Union of Africa website home page', 'democratunionofafrica.org')]
      }
    ],
    links: [{ href: 'https://democratunionofafrica.org/', label: 'Visit the website' }, GRASAG, { to: '/work/amace-2023', label: 'AMACE 2023' }]
  })
];
