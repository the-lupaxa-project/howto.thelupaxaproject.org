/**
 * Previous and next links under a howto page.
 *
 * The catalogue stores search, tag, and sort in the query string.
 * Card links keep that query, and this script walks only the matching guides.
 */

(() => {
  "use strict";

  const { onPageRender } = window.LupaxaPageLifecycle;

  const URL_PARAM_SEARCH = "search";
  const URL_PARAM_TAG = "tag";
  const URL_PARAM_SORT = "sort";
  const SORT_NEWEST = "newest";
  const CATALOGUE_LOCALE = "en-GB";

  /**
   * @param {string} value
   * @returns {string}
   */
  const normalise = (value) =>
    String(value ?? "")
      .toLocaleLowerCase(CATALOGUE_LOCALE)
      .replace(/\s+/g, " ")
      .trim();

  /**
   * @returns {Array<{category: string, slug: string, title: string, added: string, tags: string[], search: string}>}
   */
  /**
   * @param {HTMLElement} pager
   * @returns {Array<{category: string, slug: string, title: string, added: string, tags: string[], search: string}>}
   */
  const readIndex = (pager) => {
    const raw = pager.dataset.howtoIndex || "";

    if (!raw.trim()) {
      return [];
    }

    try {
      const parsed = JSON.parse(raw);

      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  };

  /**
   * @param {Array<{category: string, slug: string, title: string, added: string, tags: string[], search: string}>} items
   * @param {URLSearchParams} params
   * @returns {Array<{category: string, slug: string, title: string, added: string, tags: string[], search: string}>}
   */
  const matchingHowtos = (items, params) => {
    const search = normalise(params.get(URL_PARAM_SEARCH) || "");
    const tag = normalise(params.get(URL_PARAM_TAG) || "");
    const newest = params.get(URL_PARAM_SORT) === SORT_NEWEST;

    const visible = items.filter((item) => {
      const matchesSearch = search === "" || normalise(item.search).includes(search);
      const matchesTag = tag === "" || (item.tags || []).includes(tag);

      return matchesSearch && matchesTag;
    });

    visible.sort((left, right) => {
      if (newest && left.added !== right.added) {
        if (!left.added) {
          return 1;
        }

        if (!right.added) {
          return -1;
        }

        return right.added.localeCompare(left.added);
      }

      return left.title.localeCompare(right.title, CATALOGUE_LOCALE, {
        sensitivity: "base",
      });
    });

    return visible;
  };

  /**
   * @param {HTMLAnchorElement} link
   * @param {{category: string, slug: string, title: string} | undefined} item
   * @param {string} query
   */
  const fillLink = (link, item, query) => {
    if (!item) {
      link.hidden = true;
      link.removeAttribute("href");
      return;
    }

    const title = link.querySelector(".howto-pager__title");

    link.href = `../../${item.category}/${item.slug}/${query}`;
    link.hidden = false;

    if (title) {
      title.textContent = item.title;
    }
  };

  const renderPager = () => {
    const pager = document.querySelector("[data-howto-pager]");

    if (!(pager instanceof HTMLElement)) {
      return;
    }

    const category = pager.dataset.howtoCategory || "";
    const slug = pager.dataset.howtoSlug || "";
    const items = matchingHowtos(readIndex(pager), new URLSearchParams(window.location.search));
    const index = items.findIndex((item) => item.category === category && item.slug === slug);
    const previous = document.querySelector("[data-howto-prev]");
    const next = document.querySelector("[data-howto-next]");

    if (!(previous instanceof HTMLAnchorElement) || !(next instanceof HTMLAnchorElement)) {
      return;
    }

    const query = window.location.search;

    fillLink(previous, index > 0 ? items[index - 1] : undefined, query);
    fillLink(next, index >= 0 && index < items.length - 1 ? items[index + 1] : undefined, query);
    pager.hidden = previous.hidden && next.hidden;
  };

  onPageRender(renderPager);
})();
