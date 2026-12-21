import { Navigate, Route, Routes } from 'react-router-dom'
import { AppLayout } from './components/layout/AppLayout'
import { DashboardPage } from './pages/DashboardPage'
import { PlaceholderPage } from './pages/PlaceholderPage'

function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route
          path="/candidates"
          element={
            <PlaceholderPage
              title="Candidates"
              description="Manage candidate profiles and review their current assessment status."
              emptyTitle="No candidates to display"
              emptyDescription="Candidate records will appear here when backend integration is enabled."
            />
          }
        />
        <Route
          path="/resume-analysis"
          element={
            <PlaceholderPage
              title="Resume Analysis"
              description="Upload resumes and review extracted skills and candidate evidence."
              emptyTitle="Resume analysis workspace"
              emptyDescription="Resume upload and analysis tools are ready for backend integration."
            />
          }
        />
        <Route
          path="/job-matching"
          element={
            <PlaceholderPage
              title="Job Matching"
              description="Compare candidate skills against job description requirements."
              emptyTitle="Create a job match"
              emptyDescription="Select a candidate and job description to begin when API integration is available."
            />
          }
        />
        <Route
          path="/interview-questions"
          element={
            <PlaceholderPage
              title="Interview Questions"
              description="Prepare role-specific questions from candidate and job evidence."
              emptyTitle="No interview questions generated"
              emptyDescription="Question generation will be available in a later integration stage."
            />
          }
        />
        <Route
          path="/interview-evaluation"
          element={
            <PlaceholderPage
              title="Interview Evaluation"
              description="Review interview responses with structured, explainable criteria."
              emptyTitle="No evaluations yet"
              emptyDescription="Interview evaluation records will appear here in a future stage."
            />
          }
        />
        <Route
          path="/assessment-reports"
          element={
            <PlaceholderPage
              title="Assessment Reports"
              description="View evidence-based summaries and assessment reports."
              emptyTitle="No assessment reports"
              emptyDescription="Completed assessments and reports will be listed here."
            />
          }
        />
        <Route
          path="/settings"
          element={
            <PlaceholderPage
              title="Settings"
              description="Configure workspace preferences and application options."
              emptyTitle="Workspace settings"
              emptyDescription="Settings controls will be available in a later integration stage."
            />
          }
        />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Route>
    </Routes>
  )
}

export default App
