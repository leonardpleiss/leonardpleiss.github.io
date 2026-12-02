/**
 * Content Hub
 *
 * All website content lives in this folder.
 * To update content, edit the individual files:
 *   - profile.ts    → name, bio, location, email, university
 *   - news.ts       → news items (headline, date, type, text, optional image & links; images in public/news/)
 *   - projects.ts   → research projects, co-authors, venues, links, images
 *   - education.ts  → degrees & institutions
 *   - experience.ts → professional positions
 *   - contact.ts    → social / contact links
 *   - navigation.ts → navbar items
 */

export { profile } from "./profile";
export { news, type NewsItem, type NewsType, type NewsLink } from "./news";
export { projects, type Project } from "./projects";
export { education, type Education } from "./education";
export { experiences, type Experience } from "./experience";
export { contactLinks, type ContactLink } from "./contact";
export { navItems, type NavItem } from "./navigation";
