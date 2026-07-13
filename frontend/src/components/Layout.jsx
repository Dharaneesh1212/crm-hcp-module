import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { LayoutDashboard, MessageSquarePlus, List, UploadCloud } from 'lucide-react';

const Layout = () => {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>CRM-HCP</h2>
          <span className="badge">Pro</span>
        </div>
        <nav className="nav-menu">
          <NavLink to="/" className={({isActive}) => isActive ? "nav-item active" : "nav-item"} end>
            <LayoutDashboard size={20} /> Dashboard
          </NavLink>
          <NavLink to="/chat" className={({isActive}) => isActive ? "nav-item active" : "nav-item"}>
            <MessageSquarePlus size={20} /> AI Assistant
          </NavLink>
          <NavLink to="/interactions" className={({isActive}) => isActive ? "nav-item active" : "nav-item"}>
            <List size={20} /> Interactions
          </NavLink>
          <NavLink to="/import" className={({isActive}) => isActive ? "nav-item active" : "nav-item"}>
            <UploadCloud size={20} /> File Import
          </NavLink>
        </nav>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
