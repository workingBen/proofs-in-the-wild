import { getPermalink } from './utils/permalinks';

export const headerData = {
  links: [
    {
      text: 'Explore',
      links: [
        { text: 'Quick start', href: getPermalink('/#quick-start') },
        { text: 'Features', href: getPermalink('/#features') },
        { text: 'Our story', href: getPermalink('/#story') },
      ],
    },
    { text: 'Features', href: getPermalink('/#features') },
    { text: 'FAQs', href: getPermalink('/#faqs') },
    { text: 'Stats', href: getPermalink('/#stats') },
  ],
  actions: [{ text: 'Download', href: 'https://example.com/astrowind', target: '_blank' }],
};

export const footerData = {
  links: [
    {
      title: 'Product',
      links: [
        { text: 'Features', href: getPermalink('/#features') },
        { text: 'Quick start', href: getPermalink('/#quick-start') },
        { text: 'FAQs', href: getPermalink('/#faqs') },
      ],
    },
    {
      title: 'Demos',
      links: [
        { text: 'SaaS', href: '#' },
        { text: 'Startup', href: '#' },
        { text: 'Mobile App', href: '#' },
        { text: 'Personal', href: '#' },
        { text: 'Landing pages', href: '#' },
      ],
    },
    {
      title: 'Resources',
      links: [
        { text: 'Documentation', href: 'https://example.com/docs' },
        { text: 'Skills for AI agents', href: 'https://example.com/skills' },
        { text: 'Releases', href: 'https://example.com/releases' },
        { text: 'Discussions', href: 'https://example.com/discussions' },
      ],
    },
    {
      title: 'Company',
      links: [
        { text: 'About', href: '#' },
        { text: 'Contact', href: '#' },
        { text: 'Report an issue', href: 'https://example.com/issues' },
        { text: 'License', href: 'https://example.com/license' },
      ],
    },
  ],
  secondaryLinks: [
    { text: 'Terms', href: '#' },
    { text: 'Privacy Policy', href: '#' },
  ],
  socialLinks: [{ ariaLabel: 'Github', icon: 'tabler:brand-github', href: 'https://example.com/astrowind' }],
  footNote: `
    Made by <a class="text-blue-600 underline dark:text-muted" href="https://example.com"> Example Studio</a> · All rights reserved.
  `,
};
