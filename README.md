# IdeaGuard AI: frontend (Module 3)

```bash
cd frontend
cp .env.example .env     # set VITE_API_BASE_URL if the API is not on localhost:8000
npm install
npm run dev              # http://localhost:5173
npm run build            # type-checks, then builds with the strict CSP in place
npm run preview          # http://localhost:4173 (test the CSP here)
```

Backend CORS must allow `http://localhost:5173` and `http://localhost:4173`.
See `docs/SECTION-10-frontend-plan.md` for the architecture, accessibility and security plan.
