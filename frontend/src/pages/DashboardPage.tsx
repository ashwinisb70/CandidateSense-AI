import {
  BriefcaseBusiness,
  FileText,
  ListChecks,
  MessageSquareText,
  Upload,
  UsersRound,
  FileCheck2,
  ClipboardCheck,
  CircleCheckBig,
} from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { PageHeader } from '../components/common/PageHeader'
import { QuickActions } from '../components/dashboard/QuickActions'
import { RecentActivities } from '../components/dashboard/RecentActivities'
import { RecentCandidates } from '../components/dashboard/RecentCandidates'
import { StatCard } from '../components/dashboard/StatCard'

const summaryCards = [
  {
    label: 'Total Candidates',
    value: '128',
    icon: UsersRound,
  },
  {
    label: 'Resumes Analyzed',
    value: '86',
    icon: FileText,
  },
  {
    label: 'Job Matches',
    value: '42',
    icon: BriefcaseBusiness,
  },
  {
    label: 'Interviews Evaluated',
    value: '31',
    icon: ListChecks,
  },
] as const

const candidates = [
  {
    name: 'Alex Morgan',
    role: 'Backend Engineer',
    status: 'In review',
    score: '82%',
  },
  {
    name: 'Priya Shah',
    role: 'Frontend Engineer',
    status: 'Shortlisted',
    score: '91%',
  },
  {
    name: 'Daniel Kim',
    role: 'Data Analyst',
    status: 'Interview',
    score: '78%',
  },
] as const

const activities = [
  {
    title: 'Resume analyzed',
    description: 'Priya Shah',
    time: '12 min',
    icon: FileCheck2,
    iconClassName: 'bg-indigo-50 text-indigo-600',
  },
  {
    title: 'Job match completed',
    description: 'Backend Engineer role',
    time: '38 min',
    icon: ClipboardCheck,
    iconClassName: 'bg-sky-50 text-sky-600',
  },
  {
    title: 'Interview evaluation added',
    description: 'Daniel Kim',
    time: '2 hr',
    icon: CircleCheckBig,
    iconClassName: 'bg-emerald-50 text-emerald-600',
  },
] as const

export function DashboardPage() {
  const navigate = useNavigate()

  const actions = [
    { label: 'Upload Resume', icon: Upload, to: '/resume-analysis' },
    { label: 'Match Job Description', icon: BriefcaseBusiness, to: '/job-matching' },
    {
      label: 'Generate Interview Questions',
      icon: MessageSquareText,
      to: '/interview-questions',
    },
    { label: 'Evaluate Interview', icon: ListChecks, to: '/interview-evaluation' },
  ]

  return (
    <div className="min-w-0">
      <PageHeader
        title="Dashboard"
        description="Overview of candidate activity and assessment workflows."
        sampleData
      />

      <section
        aria-label="Dashboard sample metrics"
        className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4"
      >
        {summaryCards.map((card) => (
          <StatCard
            key={card.label}
            label={card.label}
            value={card.value}
            icon={card.icon}
            note="Sample data"
          />
        ))}
      </section>

      <section className="mt-6 grid min-w-0 gap-6 xl:grid-cols-[minmax(0,1fr)_320px]">
        <RecentCandidates candidates={[...candidates]} />
        <RecentActivities activities={[...activities]} />
      </section>

      <div className="mt-6">
        <QuickActions actions={actions} onNavigate={navigate} />
      </div>
    </div>
  )
}
