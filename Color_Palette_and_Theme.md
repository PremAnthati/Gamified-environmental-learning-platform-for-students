# Prakruthi – The Vasudha Saviour: Color Palette and Theme Design

## Overview
This document outlines the comprehensive color palette and visual theme for "Prakruthi – The Vasudha Saviour", an educational and gamified environmental learning platform. The design blends nature, purity, and learning to create a fresh, calm, and motivating digital space that inspires students (class 5 and above) to engage with sustainable development through gamification, 3D avatars, virtual experiments, and real-life environmental tasks.

## Theme Philosophy
- **Core Elements**: Nature (forests, rivers, soil, sky), Panchabhootas (Earth, Water, Fire, Air, Ether), eco-friendliness (jute, leaves, shells, flowers), education & gamification (progress, rewards, leaderboards)
- **Mood**: Calm, nature-inspired, educational
- **Style**: Organic shapes, fluid transitions, natural textures (leaves, wood grains, water ripples), soft shadows, rounded corners, minimal but lively icons
- **Overall Feel**: A modern environmental game that's fun yet informative

## Color Palette

### Primary Colors
- **Shades of Green** (Growth, Sustainability, Life)
  - Primary Green: `#3E8E41` (Deep forest green)
  - Light Green: `#A8E6A3` (Fresh leaf green)
  - Medium Green: `#6DBF57` (Vibrant growth green)

- **Water Blue Tones** (Purity, Calmness, Knowledge)
  - Primary Blue: `#00AEEF` (Clear sky blue)
  - Light Blue: `#A2D2FF` (Soft water blue)
  - Pale Blue: `#B3E5FC` (Calm ripple blue)

- **Earthy Browns** (Soil, Roots, Eco-materials)
  - Primary Brown: `#8B5A2B` (Rich soil brown)
  - Medium Brown: `#A0522D` (Root brown)
  - Light Brown: `#C2A878` (Sandy earth brown)

- **White & Off-White** (Cleanliness, Simplicity, Readability)
  - Pure White: `#FFFFFF`
  - Soft White: `#F5F5F5`
  - Off-White: `#FAFAFA`

### Accent/Secondary Colors
- **Sun Yellow/Warm Orange** (Highlights, Rewards, Progress)
  - Bright Yellow: `#FFD966`
  - Warm Orange: `#FFB347`

### Gradient: Leafy Balance (Panchabhootas)
- Deep Green (`#3E8E41`) → Aqua Blue (`#00AEEF`) → Soft Brown (`#C2A878`)
- Use for backgrounds, progress bars, and leaderboard elements

## Typography
- **Primary Font Family**: Poppins (Clean, friendly, modern)
- **Alternatives**: Nunito or Montserrat
- **Headings**: Forest Green (`#3E8E41`) - Bold, size 24-48px
- **Body Text**: Charcoal Gray (`#333333`) or Soft Brown (`#8B5A2B`) - Regular, size 14-18px
- **Accent Text**: Water Blue (`#00AEEF`) for links and highlights

## UI Element Specifications

### Buttons
- **Primary Buttons**: Green gradient from `#6DBF57` to `#3E8E41`
- **Hover Effect**: Leaf-like animation (slight scale + glow in `#A8E6A3`)
- **Secondary Buttons**: Water blue gradient from `#A2D2FF` to `#00AEEF`
- **Rounded Corners**: 8-12px radius
- **Shadows**: Soft drop shadow with 2-4px blur

### Navigation Bar
- **Background**: Earth brown (`#8B5A2B`) with subtle wood grain texture
- **Highlight Line**: Water blue (`#00AEEF`) bottom border (2-3px)
- **Active Links**: Forest green (`#3E8E41`)
- **Hover**: Light green (`#A8E6A3`) background

### Backgrounds
- **Main Background**: Soft white (`#F5F5F5`) or very light green (`#F0F8F0`) with subtle leaf pattern overlay (opacity 5-10%)
- **Section Backgrounds**: Alternating soft white and pale blue (`#B3E5FC`)
- **Modal/Card Backgrounds**: Off-white (`#FAFAFA`) with rounded corners

### Leaderboard
- **Background**: Panchabhoota gradient (Deep Green → Aqua Blue → Soft Brown)
- **Top Performer Highlight**: Warm orange glow (`#FFB347`)
- **Text**: White on gradient, forest green for names

### Avatars
- **Primary Colors**: Vibrant eco-colors grounded in natural tones
  - Earth Avatar: Earthy browns (`#8B5A2B`, `#A0522D`)
  - Water Avatar: Water blues (`#00AEEF`, `#A2D2FF`)
  - Fire Avatar: Warm oranges/yellows (`#FFB347`, `#FFD966`)
  - Air Avatar: Light blues (`#B3E5FC`, `#A2D2FF`)
  - Ether Avatar: Soft greens (`#A8E6A3`, `#6DBF57`)
- **Borders**: Forest green (`#3E8E41`) with soft shadow

### Progress Indicators & Rewards
- **Progress Bars**: Green gradient fill (`#A8E6A3` to `#3E8E41`)
- **Reward Badges**: Warm orange (`#FFB347`) with gold accent
- **Achievement Icons**: Leaf-shaped, forest green with water blue highlights

### Icons & Illustrations
- **Style**: Minimal, lively, nature-inspired
- **Colors**: Primary palette colors
- **Effects**: Soft shadows, subtle animations (gentle sway for leaves, ripple for water)

## Implementation Notes
- **Accessibility**: Ensure sufficient contrast (WCAG AA compliant)
  - Text on backgrounds: Minimum 4.5:1 ratio
  - Focus states: Clear, high-contrast outlines
- **Responsiveness**: Colors and gradients should scale well on all devices
- **Performance**: Use CSS custom properties for easy theme switching
- **Consistency**: Apply the color palette uniformly across all components

## CSS Custom Properties (Variables)
```css
:root {
  /* Primary Greens */
  --primary-green: #3E8E41;
  --light-green: #A8E6A3;
  --medium-green: #6DBF57;

  /* Water Blues */
  --primary-blue: #00AEEF;
  --light-blue: #A2D2FF;
  --pale-blue: #B3E5FC;

  /* Earth Browns */
  --primary-brown: #8B5A2B;
  --medium-brown: #A0522D;
  --light-brown: #C2A878;

  /* Whites */
  --pure-white: #FFFFFF;
  --soft-white: #F5F5F5;
  --off-white: #FAFAFA;

  /* Accents */
  --sun-yellow: #FFD966;
  --warm-orange: #FFB347;

  /* Text Colors */
  --heading-color: var(--primary-green);
  --body-color: #333333;
  --accent-color: var(--primary-blue);
}
```

This theme creates an immersive, educational environment that motivates students to learn about and engage with environmental sustainability through an intuitive, nature-inspired interface.