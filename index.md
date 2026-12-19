---
layout: default
title: Accueil
---

<h1>🍽️ Mes recettes maison</h1>

<h2 id="recettes-title">Toutes mes recettes</h2>
<div class="recette-cards" id="recetteCards">
{% for recette in site.recettes %}
  {% assign img_parts = recette.content | split: 'images/' %}
  {% assign img_name = img_parts[1] | split: ')' | first | split: '"' | first | strip %}
  <a class="recette-card" href="{{ recette.url | relative_url }}" 
     data-title="{{ recette.title | downcase }}" 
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

