---
name: frontend-pages
description: Build frontend pages, reusable components, layouts, and styling. Use for modern web development with frameworks like React, Next.js, or vanilla HTML/CSS/JS.
---

# Frontend Pages & Components

## Instructions

1. **Page Structure**
   - Organize content using semantic HTML (`<header>`, `<main>`, `<footer>`)
   - Maintain consistent layout structure across pages
   - Use container components to control spacing and alignment

2. **Component Development**
   - Build reusable components (buttons, cards, forms)
   - Pass props or attributes for dynamic content
   - Keep components small and focused (single responsibility)

3. **Layout & Styling**
   - Use CSS frameworks (Tailwind, Bootstrap) or CSS-in-JS (styled-components)
   - Maintain responsive design (mobile-first approach)
   - Apply consistent typography, color palette, and spacing
   - Use Flexbox or CSS Grid for layout control

4. **Interactions & State**
   - Handle UI state using hooks (React) or vanilla JS
   - Implement event handlers for buttons, forms, and other interactive elements
   - Use transitions and animations for smoother UI experiences

## Best Practices
- Keep components reusable and modular
- Follow naming conventions for classes and components
- Minimize inline styles; prefer classes or styled components
- Use semantic HTML for accessibility
- Optimize images and assets for performance

## Example Structure (React + Tailwind CSS)
```jsx
// App.jsx
import React from 'react';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import Footer from './components/Footer';

const App = () => {
  return (
    <div className="font-sans text-gray-800">
      <Navbar />
      <main>
        <Hero />
        {/* Other page sections */}
      </main>
      <Footer />
    </div>
  );
};

export default App;
