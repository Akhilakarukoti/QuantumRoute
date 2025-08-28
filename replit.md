# Quantum Path Planner for Delivery Vehicles

## Overview

This project is a Streamlit-based web application that compares classical and quantum-inspired path planning algorithms for delivery vehicle route optimization. The application provides an interactive interface for visualizing delivery routes on maps, managing vehicle and location data, and analyzing the performance differences between traditional optimization methods and quantum-inspired approaches.

The system addresses the Traveling Salesman Problem (TSP) in the context of delivery logistics, allowing users to input delivery locations and vehicle specifications, then compare the efficiency of different routing algorithms through visual map representations and performance metrics.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
The application uses Streamlit as the primary web framework, providing a reactive single-page application with multiple views accessed through sidebar navigation. The frontend architecture follows a component-based approach with separate pages for route planning, map visualization, performance dashboards, and data management.

**Key Design Decisions:**
- **Streamlit Framework**: Chosen for rapid prototyping and built-in reactive state management, enabling quick development of data-driven applications
- **Session State Management**: Uses Streamlit's session state to maintain optimizer instances and results across page navigation
- **Wide Layout Configuration**: Optimized for map visualizations and data tables that benefit from horizontal screen space

### Backend Architecture
The backend follows a modular architecture with separate classes handling distinct responsibilities:

**Core Components:**
- **DataManager**: Handles CSV-based data persistence for vehicles and delivery locations
- **ClassicalOptimizer**: Implements traditional routing algorithms including nearest neighbor heuristic and Dijkstra's algorithm
- **QuantumOptimizer**: Simulates quantum-inspired optimization using QAOA (Quantum Approximate Optimization Algorithm) approach with QUBO matrix formulation
- **MapUtils**: Provides geographic utilities and Folium map integration for route visualization

**Architecture Benefits:**
- **Separation of Concerns**: Each module handles a specific domain (data, optimization, visualization)
- **Algorithm Comparison**: Parallel implementation of classical and quantum approaches enables direct performance comparison
- **Extensibility**: Modular design allows easy addition of new optimization algorithms

### Data Storage Solutions
The application uses a file-based storage approach with CSV files for simplicity and portability:

**Storage Strategy:**
- **CSV Files**: Vehicle specifications and delivery locations stored in separate CSV files
- **Local Data Directory**: All data files organized in a dedicated `data/` directory
- **Auto-initialization**: CSV files created with proper headers if they don't exist

**Rationale**: CSV storage was chosen over a database for ease of deployment, data portability, and reduced complexity for the prototype phase. This approach supports the application's educational and demonstration purposes while maintaining data persistence.

### Geographic Processing
The system implements custom geographic calculations and map rendering:

**Geographic Components:**
- **Haversine Distance Calculation**: Custom implementation for accurate distance calculations between coordinates
- **Distance Matrix Generation**: Pre-computed distance matrices for optimization algorithms
- **Interactive Map Rendering**: Folium integration for dynamic route visualization

### Optimization Engine Design
The application implements a dual-algorithm approach for route optimization:

**Classical Optimization:**
- **Nearest Neighbor Heuristic**: Greedy algorithm for TSP solving
- **NetworkX Integration**: Leverages graph algorithms for advanced routing capabilities
- **Distance Matrix Optimization**: Efficient distance calculations using pre-computed matrices

**Quantum-Inspired Optimization:**
- **QUBO Formulation**: Converts TSP to Quadratic Unconstrained Binary Optimization problem
- **Quantum Simulation**: Simulates quantum algorithm behavior without requiring quantum hardware
- **QAOA-like Approach**: Implements quantum approximate optimization concepts

## External Dependencies

### Core Web Framework
- **Streamlit**: Primary web application framework for reactive UI components and state management
- **streamlit-folium**: Integration package for embedding Folium maps in Streamlit applications

### Data Processing Libraries
- **Pandas**: Data manipulation and CSV file handling for vehicle and location data
- **NumPy**: Numerical computations for distance matrices and optimization calculations

### Visualization and Mapping
- **Plotly Express & Graph Objects**: Interactive charting and visualization for performance dashboards
- **Folium**: Interactive map generation and geographic visualization
- **Folium TileLayer Support**: Multiple map styles including OpenStreetMap, CartoDB, and Stamen tiles

### Graph and Network Analysis
- **NetworkX**: Graph algorithms and network analysis for classical routing optimization

### Scientific Computing
- **Math Module**: Standard mathematical functions for geographic calculations
- **Random Module**: Stochastic elements in quantum simulation and algorithm testing

The application is designed to run entirely with Python standard library and common scientific computing packages, avoiding complex quantum computing frameworks while still demonstrating quantum-inspired optimization concepts through simulation.