(() => {
  const sections = [
    {
      label: 'Escritos',
      languages: [
        ['Português', '/collections/blog_pt'],
        ['English', '/collections/blog_en'],
      ],
    },
    {
      label: 'Notas',
      languages: [
        ['Português', '/collections/microposts_pt'],
        ['English', '/collections/microposts_en'],
      ],
    },
    {
      label: 'Leituras',
      languages: [
        ['Português', '/collections/books_pt'],
        ['English', '/collections/books'],
      ],
    },
    {
      label: 'Fotografias',
      languages: [
        ['Português', '/collections/photos_pt'],
        ['English', '/collections/photos'],
      ],
    },
    {
      label: 'Na mídia',
      languages: [
        ['Português', '/collections/media_pt'],
        ['English', '/collections/media_en'],
      ],
      shared: [['Datas originais da imprensa', '/collections/media_dates']],
    },
    {
      label: 'Ferramentas',
      languages: [
        ['Português', '/collections/tools_pt'],
        ['English', '/collections/tools_en'],
      ],
    },
    {
      label: 'Página inicial',
      languages: [
        ['Português', '/collections/site_settings/entries/site_settings_pt'],
        ['English', '/collections/site_settings/entries/site_settings_en'],
      ],
    },
    {
      label: 'Sobre',
      languages: [
        ['Agora', '/collections/pages_pt/entries/now_pt'],
        ['O que uso e sobre o site', '/collections/pages_pt/entries/colophon_pt'],
        ['Blogs recomendados', '/collections/pages_pt/entries/blogroll_pt'],
        ['Português', '/collections/pages_pt/entries/about_pt'],
        ['Now', '/collections/pages_en/entries/now_en'],
        ['What I use and about this site', '/collections/pages_en/entries/colophon_en'],
        ['Blogroll', '/collections/pages_en/entries/blogroll_en'],
        ['English', '/collections/pages_en/entries/about_en'],
      ],
    },
    {
      label: 'Pesquisa',
      languages: [
        ['Português', '/collections/pages_pt/entries/papers_pt'],
        ['English', '/collections/pages_en/entries/papers_en'],
      ],
    },
    {
      label: 'Newsletter',
      languages: [
        ['Português', '/collections/newsletter/entries/newsletter_pt'],
        ['English', '/collections/newsletter/entries/newsletter_en'],
      ],
    },
  ];

  const sharedSections = [
    ['Kit de mídia', '/collections/media_kit'],
    ['Links e perfis', '/collections/profile_links'],
    ['Comentários', '/collections/comments'],
  ];

  const route = () => window.location.hash.replace(/^#/, '');

  const makeLink = ([label, path], currentRoute) => {
    const link = document.createElement('a');
    link.className = 'site-cms-nav__link';
    link.href = `#${path}`;
    link.textContent = label;
    if (currentRoute === path || currentRoute.startsWith(`${path}/`)) {
      link.setAttribute('aria-current', 'page');
    }
    return link;
  };

  const makeNav = (currentRoute) => {
    const nav = document.createElement('nav');
    nav.className = 'site-cms-nav';
    nav.dataset.route = currentRoute;
    nav.setAttribute('aria-label', 'Seções do site');

    const heading = document.createElement('p');
    heading.className = 'site-cms-nav__heading';
    heading.textContent = 'Seções do site';
    nav.append(heading);

    for (const section of sections) {
      const group = document.createElement('details');
      group.className = 'site-cms-nav__group';
      const summary = document.createElement('summary');
      summary.textContent = section.label;
      group.append(summary);

      const links = document.createElement('div');
      links.className = 'site-cms-nav__links';
      for (const language of section.languages) links.append(makeLink(language, currentRoute));
      for (const item of section.shared || []) links.append(makeLink(item, currentRoute));
      group.append(links);

      if ([...section.languages, ...(section.shared || [])].some(([, path]) =>
        currentRoute === path || currentRoute.startsWith(`${path}/`),
      )) {
        group.open = true;
      }
      nav.append(group);
    }

    const sharedHeading = document.createElement('p');
    sharedHeading.className = 'site-cms-nav__heading site-cms-nav__heading--shared';
    sharedHeading.textContent = 'Compartilhado';
    nav.append(sharedHeading);

    const sharedLinks = document.createElement('div');
    sharedLinks.className = 'site-cms-nav__shared';
    for (const item of sharedSections) sharedLinks.append(makeLink(item, currentRoute));
    const moderation = document.createElement('a');
    moderation.className = 'site-cms-nav__link';
    moderation.href = '/admin/moderation.html';
    moderation.textContent = 'Moderação';
    sharedLinks.append(moderation);
    nav.append(sharedLinks);
    return nav;
  };

  const findCollectionTree = () => [...document.querySelectorAll('[role="tree"]')]
    .find((tree) => tree.querySelectorAll('[role="treeitem"]').length >= 10);

  let updateQueued = false;
  const updateNavigation = () => {
    updateQueued = false;
    const tree = findCollectionTree();
    if (!tree) return;

    const parent = tree.parentElement;
    if (!parent) return;

    let nav = parent.querySelector(':scope > .site-cms-nav');
    const currentRoute = route();
    if (!nav || nav.dataset.route !== currentRoute) {
      nav = makeNav(currentRoute);
      const previousNav = parent.querySelector(':scope > .site-cms-nav');
      if (previousNav) previousNav.replaceWith(nav);
      else parent.insertBefore(nav, tree);
    }

    tree.classList.add('site-cms-native-nav-hidden');
  };

  const scheduleUpdate = () => {
    if (updateQueued) return;
    updateQueued = true;
    window.requestAnimationFrame(updateNavigation);
  };

  const observer = new MutationObserver(scheduleUpdate);
  observer.observe(document.documentElement, { childList: true, subtree: true });
  window.addEventListener('hashchange', scheduleUpdate);
  scheduleUpdate();
})();
