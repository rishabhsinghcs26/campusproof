-- Source Registry (spec §5.1): the KINDS of source CampusProof may use, and how.
-- These rows are facts about our own method, not data about any college,
-- so is_registry = TRUE and data_origin is left NULL (see DECISIONS.md I6).
-- Documents for a specific college (e.g. one NIRF PDF) are added in M1 with college_id set.

INSERT INTO sources (is_registry, name, type, status, url, notes) VALUES
(TRUE, 'NIRF institutional data submissions (one PDF per institution per year)',
       'OFFICIAL_SUBMISSION', 'PERMITTED', 'https://www.nirfindia.org/',
       'Self-reported by each institution to NIRF; labelled "Institution''s NIRF submission". Graduating in minimum time, placed, median salary of placed graduates, higher studies, per program and year.'),

(TRUE, 'College''s own placement report or fee page',
       'INSTITUTION_PUBLISHED', 'PERMITTED', NULL,
       'Public page. Short facts with a link: fees, a published highest package if stated, claims.'),

(TRUE, 'College ads and website headline claims',
       'CLAIM_SOURCE', 'PERMITTED', NULL,
       'Claims to be checked. Short quote, link and capture date only.'),

(TRUE, 'Reddit (official Data API via PRAW, OAuth)',
       'STUDENT_VOICE', 'PERMITTED', 'https://www.reddit.com/dev/api/',
       'Posts and comments mentioning the college in relevant subreddits, within API terms. No usernames stored. Deleted after the event.'),

(TRUE, 'YouTube Data API (commentThreads on campus-tour and review videos)',
       'STUDENT_VOICE', 'PERMITTED', 'https://developers.google.com/youtube/v3',
       'Comments within API terms; video thumbnails shown as linked photos. Refreshed or deleted within 30 days.'),

(TRUE, 'Team Google Form (with consent checkbox)',
       'SURVEY', 'PERMITTED', NULL,
       'First-hand reviews and optional photos from students who gave consent.'),

(TRUE, 'Wikimedia Commons',
       'PHOTO', 'PERMITTED', 'https://commons.wikimedia.org/',
       'Campus photos with licence and credit shown on every photo.'),

(TRUE, 'Google Places API',
       'PHOTO', 'LIVE_ONLY', 'https://developers.google.com/maps/documentation/places/web-service',
       'Optional feature only. Shown live with required attribution; never stored.'),

(TRUE, 'Quora', 'DISCUSSION', 'LINK_ONLY', 'https://www.quora.com/',
       '"More discussions" search link only. Nothing copied.'),

(TRUE, 'Shiksha', 'DISCUSSION', 'LINK_ONLY', 'https://www.shiksha.com/',
       '"More discussions" search link only. Nothing copied.'),

(TRUE, 'Careers360', 'DISCUSSION', 'LINK_ONLY', 'https://www.careers360.com/',
       '"More discussions" search link only. Nothing copied.'),

(TRUE, 'Collegedunia', 'DISCUSSION', 'LINK_ONLY', 'https://collegedunia.com/',
       '"More discussions" search link only. Nothing copied.'),

(TRUE, 'AISHE (All India Survey on Higher Education)',
       'OFFICIAL_CONTEXT', 'PERMITTED', 'https://aishe.gov.in/',
       'Later; not needed for the demo.');
