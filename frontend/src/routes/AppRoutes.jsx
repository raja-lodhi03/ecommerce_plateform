import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './ProtectedRoute'

import StoreLayout from '../layouts/StoreLayout'
import SellerLayout from '../layouts/SellerLayout'
import AdminLayout from '../layouts/AdminLayout'

import Home from '../pages/public/Home'
import Login from '../pages/auth/Login'
import Signup from '../pages/auth/Signup'
import VerifyOtp from '../pages/auth/VerifyOtp'
import ForgotPassword from '../pages/auth/ForgotPassword'
import ChangePassword from '../pages/auth/ChangePassword'
import SellerDashboard from '../pages/seller/Dashboard'
import AdminDashboard from '../pages/admin/Dashboard'

export default function AppRoutes() {
  return (
    <Routes>
      {/* Public storefront: visitors can browse without logging in */}
      <Route element={<StoreLayout />}>
        <Route path="/" element={<Home />} />
      </Route>

      {/* Auth pages */}
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/verify-otp" element={<VerifyOtp />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route
        path="/change-password"
        element={
          <ProtectedRoute>
            <ChangePassword />
          </ProtectedRoute>
        }
      />

      {/* Seller panel: only role "seller" */}
      <Route
        path="/seller"
        element={
          <ProtectedRoute roles={['seller']}>
            <SellerLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<SellerDashboard />} />
      </Route>

      {/* Admin panel: only role "admin" */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute roles={['admin']}>
            <AdminLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<AdminDashboard />} />
      </Route>

      <Route path="*" element={<div className="center-page">Page not found</div>} />
    </Routes>
  )
}