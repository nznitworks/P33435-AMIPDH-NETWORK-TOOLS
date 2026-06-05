# Chunk 5: Config & Entry

```json
### frontend/package.json
{
  "name": "network-check",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "serve": "vite preview"
  },
  "dependencies": {
    "@tanstack/react-query": "^4.29.3",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "tailwindcss": "^3.2.7"
  },
  "devDependencies": {
    "@types/node": "^18.6.2",
    "@types/react": "^18.0.24",
    "@types/react-dom": "^18.0.9",
    "autoprefixer": "^10.4.7",
    "postcss": "^8.4.13",
    "typescript": "^4.6.2",
    "vite": "^3.0.0"
  }
}
```

```ts
### frontend/vite.config.ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from 'tailwindcss';

export default defineConfig({
  plugins: [react()],
  css: {
    postcss: {
      plugins: [
        tailwindcss,
        require('autoprefixer'),
      ],
    },
  },
});
```

```json
### frontend/tsconfig.json
{
  "compilerOptions": {
    "target": "es2016",
    "lib": ["dom", "esnext"],
    "jsx": "react-jsx",
    "outDir": "./dist/",
    "module": "esnext",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src"]
}
```

```ts
### frontend/tailwind.config.ts
import { defineConfig } from 'tailwindcss';

export default defineConfig({
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
});
```

```plaintext
### frontend/.env.example
VITE_API_URL=http://localhost:3000
```

```tsx
### frontend/src/App.tsx
import React from 'react';
import CheckForm from './components/CheckForm/CheckForm';

const App = () => {
  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    // Handle form submission logic here
  };

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <CheckForm title="Network Check" description="Enter your network details to perform a check." onSubmit={handleSubmit}>
        {/* Add input fields and other form elements here */}
      </CheckForm>
    </div>
  );
};

export default App;
```

```tsx
### frontend/src/main.tsx
import React from 'react';
import ReactDOM from 'react-dom';
import App from './App';

ReactDOM.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
  document.getElementById('root')
);
```