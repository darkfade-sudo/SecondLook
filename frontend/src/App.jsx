import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Navbar from './components/Navbar'
import ProtectedRoute from './components/ProtectedRoute'
import Loader from './components/Loader'
import Auth from './pages/Auth'
import Dashboard from './pages/Dashboard'
import Payees from './pages/Payees'
import NewCheck from './pages/NewCheck'
import CheckDetail from './pages/CheckDetail'
import NotFound from './pages/NotFound'

function AppRoutes() {
  const { user, loading } = useAuth()
  if (loading) return <Loader />

  return (
    <>
      {user && <Navbar />}
      <Routes>
        <Route path="/login" element={user ? <Navigate to="/" /> : <Auth mode="login" />} />
        <Route path="/register" element={user ? <Navigate to="/" /> : <Auth mode="register" />} />
        <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/payees" element={<ProtectedRoute><Payees /></ProtectedRoute>} />
        <Route path="/check/new" element={<ProtectedRoute><NewCheck /></ProtectedRoute>} />
        <Route path="/checks/:id" element={<ProtectedRoute><CheckDetail /></ProtectedRoute>} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  )
}
