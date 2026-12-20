---
layout: default
title: Accueil
---

<div class="recettes-header">
  <h2 id="recettes-title" class="recettes-title" hidden></h2>
  <div class="sort-controls" role="group" aria-label="Trier les recettes">
    <button type="button" class="sort-btn" data-sort="alpha" title="Ordre alphabétique (A → Z)" aria-label="Trier par ordre alphabétique" aria-pressed="false">🔤</button>
    <button type="button" class="sort-btn" data-sort="date" title="Date d'ajout (la plus récente en premier)" aria-label="Trier par date d'ajout, la plus récente en premier" aria-pressed="true">📅</button>
    <button type="button" class="sort-btn" data-sort="random" title="Ordre aléatoire" aria-label="Trier dans un ordre aléatoire" aria-pressed="false">🎲</button>
  </div>
  <button type="button" class="theme-toggle" id="themeToggle" aria-expanded="false" aria-controls="themeFilters" title="Afficher ou masquer les filtres par thème">
    🎛️ Filtrer<span class="theme-toggle-count" id="themeToggleCount" hidden></span>
  </button>
</div>

<div class="theme-filters" id="themeFilters" role="group" aria-label="Filtrer les recettes par thème (plusieurs thèmes cochables à la fois)">
  <span class="theme-filters-label">Thèmes :</span>
  <div class="theme-group" role="group" aria-label="Type de plat">
    <span class="theme-group-label">Type</span>
    <button type="button" class="theme-btn" data-theme="" aria-pressed="true" title="Afficher toutes les recettes">Tous</button>
    <button type="button" class="theme-btn" data-theme="entree" aria-pressed="false">🥗 Entrée</button>
    <button type="button" class="theme-btn" data-theme="aperitif" aria-pressed="false">🍸 Apéritif</button>
    <button type="button" class="theme-btn" data-theme="plat" aria-pressed="false">🍽️ Plat</button>
    <button type="button" class="theme-btn" data-theme="dessert" aria-pressed="false">🍰 Dessert</button>
    <button type="button" class="theme-btn" data-theme="petit_dejeuner" aria-pressed="false">🥐 Petit-déj</button>
    <button type="button" class="theme-btn" data-theme="accompagnement" aria-pressed="false">🥖 Accompagnement</button>
    <button type="button" class="theme-btn" data-theme="base" aria-pressed="false">🧩 Base</button>
  </div>
  <div class="theme-group" role="group" aria-label="Spécificités">
    <span class="theme-group-label">Spécificités</span>
    <button type="button" class="theme-btn" data-theme="vegetarien" aria-pressed="false">🥬 Végétarien</button>
    <button type="button" class="theme-btn" data-theme="vegan" aria-pressed="false">🌱 Vegan</button>
    <button type="button" class="theme-btn" data-theme="viande" aria-pressed="false">🥩 Viande</button>
    <button type="button" class="theme-btn" data-theme="poisson" aria-pressed="false">🐟 Poisson</button>
    <button type="button" class="theme-btn" data-theme="saison" aria-pressed="false">🍂 Saison</button>
  </div>
</div>

<div class="recette-cards" id="recetteCards">
{% assign recettes = site.recettes | sort: "date" | reverse %}
{% for recette in recettes %}
  {% assign themes = site.data.themes[recette.slug] %}
  {% assign img_parts = recette.content | split: 'images/' %}
  {% assign img_name = img_parts[1] | split: ')' | first | split: '"' | first | strip %}
  <a class="recette-card" href="{{ recette.url | relative_url }}" 
     data-title="{{ recette.title | downcase }}" 
     data-date="{{ recette.date | date: '%Y-%m-%d' }}"
     data-tags="{% if recette.tags %}{{ recette.tags | join: ',' | downcase }}{% endif %}" 
     data-themes="{% if themes %}{{ themes | join: ',' }}{% endif %}"
     data-content="{{ recette.content | strip_html | downcase }}">
    {% if img_parts.size > 1 and img_name != '' %}
    <img class="recette-card-img" src="{{ site.baseurl }}/images/{{ img_name }}" alt="" loading="lazy">
    {% else %}
    <div class="recette-card-img recette-card-placeholder" aria-hidden="true">🍽️</div>
    {% endif %}
    <div class="recette-card-content">
      <h3>{{ recette.title }}</h3>
    </div>
  </a>
{% endfor %}
</div>
