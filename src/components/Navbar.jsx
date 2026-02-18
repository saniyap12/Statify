import React from 'react';
import { Navbar, Nav, Container, NavDropdown } from 'react-bootstrap';
import { Link } from 'react-router-dom';
import 'bootstrap/dist/css/bootstrap.css';

function CustomNavbar() {
  return (
    <Navbar expand="lg"> 
    {/* bg="dark" data-bs-theme="dark" */}
      <Container>
      <Navbar.Brand as={Link} to="/">Statify</Navbar.Brand>
      <Navbar.Toggle aria-controls="basic-navbar-nav" />
      <Navbar.Collapse id="basic-navbar-nav">
      <Nav className="me-auto">
      <Nav.Link as={Link} to="/">Home</Nav.Link>
            <Nav.Link href="https://www.spotify.com">Spotify</Nav.Link>
            <Nav.Link as={Link} to="/instant-stats">Your Stats</Nav.Link>
            <NavDropdown title="Dropdown" id="basic-nav-dropdown">
              <NavDropdown.Item href="#action/3.1">Action</NavDropdown.Item>
              <NavDropdown.Item href="#action/3.2">
                Another action
              </NavDropdown.Item>
              <NavDropdown.Item href="#action/3.3">Something</NavDropdown.Item>
              <NavDropdown.Divider />
              <NavDropdown.Item href="#action/3.4">
                Separated link
              </NavDropdown.Item>
            </NavDropdown>
            <Nav.Link href="http://localhost:8000/login">Login with Spotify</Nav.Link>
          </Nav>
      </Navbar.Collapse>
      </Container>
    </Navbar>
  );
}

export default CustomNavbar;
