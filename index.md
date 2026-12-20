---
layout: default
title: Accueil
---

<h1 class="accueil-title">🍽️ Mes recettes maison</h1>

<div class="recettes-header">
  <h2 id="recettes-title" class="recettes-title" hidden></h2>
  <div class="sort-controls" role="group" aria-label="Trier les recettes">
    <button type="button" class="sort-btn" data-sort="alpha" title="Ordre alphabétique (A → Z)" aria-label="Trier par ordre alphabétique" aria-pressed="false">🔤</button>
    <button type="button" class="sort-btn" data-sort="date" title="Date d'ajout (la plus récente en premier)" aria-label="Trier par date d'ajout, la plus récente en premier" aria-pressed="true">📅</button>
    <button type="button" class="sort-btn" data-sort="random" title="Ordre aléatoire" aria-label="Trier dans un ordre aléatoire" aria-pressed="false">🎲</button>
  </div>
</div>

<div class="recette-cards" id="recetteCards">
{% assign recettes = site.recettes | sort: "date" | reverse %}
{% for recette in recettes %}
  {% assign img_parts = recette.content | split: 'images/' %}
  {% assign img_name = img_parts[1] | split: ')' | first | split: '"' | first | strip %}
  <a class="recette-card" href="{{ recette.url | relative_url }}" 
     data-title="{{ recette.title | downcase }}" 
     data-date="{{ recette.date | date: '%Y-%m-%d' }}"
     data-tags="{% if recette.tags %}{{ recette.tags | join: ',' | downcase }}{% endif %}" 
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
