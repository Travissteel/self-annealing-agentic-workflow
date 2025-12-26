# Content Creation & SEO

> Generate optimized content for directories, blogs, and landing pages

## Goal

- Create SEO-optimized content at scale
- Generate city pages, service pages, blog posts
- Optimize for both traditional SEO and LLM search engines
- Maintain consistent brand voice across content

---

## Inputs

### Required
| Input | Type | Description | Example |
|-------|------|-------------|---------|
| content_type | string | Type of content | "city_page", "blog_post", "landing_page", "comparison" |
| topic | string | Main subject | "hypnotherapy in Austin" |
| target_keyword | string | Primary SEO keyword | "hypnotherapist near me austin" |
| word_count | int | Target length | 1500 |

### Optional
| Input | Type | Default | Description |
|-------|------|---------|-------------|
| secondary_keywords | list | [] | LSI and related terms |
| tone | string | "professional" | Voice style |
| cta | string | null | Call to action |
| template | string | null | Template to follow |

---

## Tools & Scripts

### Execution Scripts
| Script | Purpose | Location |
|--------|---------|----------|
| content_generator.py | AI content creation | `execution/` |
| seo_optimizer.py | Keyword optimization | `execution/` |
| bulk_content_creator.py | Scale content production | `execution/` |
| llm_optimizer.py | Optimize for AI search | `execution/` |

### External APIs/MCPs
| Service | Purpose | Auth Required |
|---------|---------|---------------|
| Claude API | Content generation | ANTHROPIC_API_KEY |
| SurferSEO | Optimization scoring | SURFER_API_KEY |
| Ahrefs | Keyword research | AHREFS_API_KEY |

---

## Content Types

### 1. City/Location Pages
**Purpose:** Rank for "[service] in [city]" searches
**Structure:**
- H1: [Service] in [City], [State]
- Intro paragraph with local context
- Why choose [service] in [city]
- What to expect
- How to find the right [provider]
- Local resources/landmarks
- FAQ section (5-8 questions)
- CTA to directory listings

### 2. Service/Condition Pages
**Purpose:** Rank for "[service] for [condition]" searches
**Structure:**
- H1: [Service] for [Condition]
- What is [condition]
- How [service] helps
- What to expect in sessions
- Success indicators
- Finding a specialist
- FAQ section
- CTA

### 3. Blog Posts
**Purpose:** Build authority, answer questions, internal linking
**Structure:**
- Hook opening
- Problem/question acknowledgment
- Detailed answer/solution
- Expert insights
- Actionable takeaways
- Related internal links
- CTA

### 4. Comparison Pages
**Purpose:** Capture comparison searches, build trust
**Structure:**
- H1: [Option A] vs [Option B]
- Quick comparison table
- Detailed breakdown of each
- Pros and cons
- Who should choose what
- Our recommendation
- CTA

---

## Process (Step-by-Step)

### Phase 1: Research
1. Validate target keyword (volume, difficulty)
2. Analyze top 5 ranking pages
3. Identify content gaps
4. Gather unique data/stats
5. Note competitor weaknesses

### Phase 2: Outline
1. Create H2/H3 structure
2. Map keywords to sections
3. Plan internal links
4. Identify multimedia needs
5. Define unique angles

### Phase 3: Draft
1. Generate initial draft via AI
2. Ensure keyword placement:
   - Title tag
   - H1
   - First 100 words
   - H2s naturally
   - Throughout body
3. Add local/specific details
4. Include stats and citations

### Phase 4: Optimize
1. Check SEO score (Surfer/similar)
2. Optimize meta title (<60 chars)
3. Optimize meta description (<155 chars)
4. Add schema markup
5. Ensure internal links
6. Add external authority links

### Phase 5: LLM Optimization
1. Add structured FAQ section
2. Include quotable statements
3. Provide clear definitions
4. Add comparison tables
5. Ensure factual accuracy
6. Add "According to..." citations

### Phase 6: Publish
1. Upload to WordPress
2. Set featured image
3. Add categories/tags
4. Submit to Search Console
5. Queue for social sharing

---

## Outputs

### Deliverables (Cloud)
| Output | Format | Location |
|--------|--------|----------|
| Published content | WordPress | Site |
| Content doc | Google Doc | Drive folder |
| SEO checklist | Sheet | Project tracker |

### Intermediates (Local)
| Output | Format | Location |
|--------|--------|----------|
| Draft content | MD | `.tmp/content_drafts/` |
| Outlines | MD | `.tmp/outlines/` |
| Research notes | JSON | `.tmp/research/` |

---

## LLM Search Optimization

Modern content must be optimized for AI search engines (Perplexity, ChatGPT, Claude). Key strategies:

### 1. Structured Data
- Clear FAQ schema
- How-to schema
- Local business schema
- Article schema with author

### 2. Quotable Content
- Include definitive statements
- Add statistics with sources
- Create comparison tables
- Provide clear definitions

### 3. Authority Signals
- Cite reputable sources
- Include expert quotes
- Reference studies/research
- Display credentials

### 4. Content Freshness
- Include dates/timeframes
- Update regularly
- Add "last updated" dates
- Reference current events

### 5. Clear Structure
- Descriptive headings
- Logical hierarchy
- Summary sections
- Table of contents for long content

---

## Templates

### City Page Template
```markdown
# [Service] in [City], [State] | Find Local [Providers]

Looking for [service] in [City]? [One sentence hook about local scene].

## Why Choose [Service] in [City]

[2-3 paragraphs about local benefits, culture fit, accessibility]

## What to Expect from [Service] in [City]

[Explain process, typical experience]

## How to Find the Right [Provider] in [City]

[Guidance on selection criteria]

## [City] [Service] Directory

Browse verified [providers] in [City] below. [CTA to listings]

## Frequently Asked Questions

### How much does [service] cost in [City]?
[Answer with local context]

### How many sessions will I need?
[Answer]

[3-5 more FAQs]

## Find Your [Provider] in [City] Today

[Strong CTA paragraph]
```

---

## Edge Cases & Constraints

### Known Limitations
- AI content needs human review
- Avoid duplicate content across city pages
- Some topics need expert verification
- Thin content risks penalization

### Quality Rules
- Minimum 800 words for ranking pages
- Unique content per page (>70% unique)
- Readability: 8th grade level
- No keyword stuffing (2-3% density max)

---

## Error Handling

### Common Issues
| Issue | Cause | Resolution |
|-------|-------|------------|
| Thin content | Too generic | Add local specifics |
| Over-optimized | Too many keywords | Natural rewrite |
| Low engagement | Poor hook | Rewrite intro |
| Not ranking | Wrong keyword | Reassess target |

### Self-Annealing Notes

- **Dec 2024:** Created for Hypnotherapy Finder content strategy
- City pages need truly unique local details to avoid thin content
- LLM optimization showing results in Perplexity citations
- FAQ sections consistently improve featured snippet capture

---

## Example Usage

```
User: "Create 10 city pages for hypnotherapy in major Texas cities"

Agent plan:
1. Get list: Houston, Dallas, Austin, San Antonio, Fort Worth, etc.
2. Research local keywords for each city
3. Generate unique outlines per city
4. Draft content with local details
5. Optimize for SEO + LLM
6. Upload to WordPress via REST API
7. Verify all published correctly

Expected output:
- 10 published city pages
- Each 1200-1500 words
- Unique local content
- SEO optimized
- Schema markup added
```

---

## Changelog

| Date | Change | Author |
|------|--------|--------|
| Dec 2024 | Initial creation | Travis |
