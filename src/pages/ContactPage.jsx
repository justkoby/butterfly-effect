import React, { useState } from 'react';
import { Mail, Phone, MapPin, Send, MessageCircle } from 'lucide-react';
import SEO from '../components/SEO';

export default function ContactPage() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    company: '',
    message: ''
  });
  const [submitted, setSubmitted] = useState(false);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    window.open(whatsappUrl, '_blank', 'noopener');
    setSubmitted(true);
  };

  const whatsappUrl = `https://wa.me/233546379235?text=${encodeURIComponent(
    [
      `Hi, I'm ${formData.name}.`,
      formData.company && `Company: ${formData.company}`,
      `Email: ${formData.email}`,
      `\n${formData.message}`
    ].filter(Boolean).join('\n')
  )}`;

  return (
    <div className="contact-page">
      <SEO 
        title="Contact Us — Start a Project | Accra, Ghana" 
        description="Contact Butterfly Effect Concepts design studio in Accra, Ghana. Reach out to collaborate on brand identity, packaging, visual systems, or digital platforms." 
        path="/contact" 
        keywords="contact Butterfly Effect Concepts, hire branding agency Accra, graphic designer contact Ghana, Accra design studio inquiry, butterfly effect concepts ghana phone"
      />
      <section className="page-section">
        <div className="section-container">
          <span className="section-subtitle">Get In Touch</span>
          <h1 className="section-title">Let’s Start Talking</h1>
          <p className="section-desc">
            We would love to hear from you — whether you have a concrete project in mind or want to discuss strategic branding for your business in Ghana or abroad.
          </p>

          <div className="contact-grid">
            <div className="glass-card" style={{ padding: '3rem' }}>
              {!submitted ? (
                <form onSubmit={handleSubmit}>
                  <div className="form-group">
                    <label htmlFor="name">Full Name</label>
                    <input
                      type="text"
                      id="name"
                      name="name"
                      className="form-control"
                      placeholder="Jane Doe"
                      required
                      value={formData.name}
                      onChange={handleInputChange}
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="email">Email Address</label>
                    <input
                      type="email"
                      id="email"
                      name="email"
                      className="form-control"
                      placeholder="jane@company.com"
                      required
                      value={formData.email}
                      onChange={handleInputChange}
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="company">Company / Organization</label>
                    <input
                      type="text"
                      id="company"
                      name="company"
                      className="form-control"
                      placeholder="Acme Studio"
                      value={formData.company}
                      onChange={handleInputChange}
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="message">Message Details</label>
                    <textarea
                      id="message"
                      name="message"
                      className="form-control"
                      rows="5"
                      placeholder="Tell us about your brand, goals, and visual design requirements..."
                      required
                      value={formData.message}
                      onChange={handleInputChange}
                    ></textarea>
                  </div>

                  <button type="submit" className="cta-button" style={{ width: '100%' }}>
                    Send on WhatsApp <Send size={18} />
                  </button>
                </form>
              ) : (
                <div style={{ textAlign: 'center', padding: '2rem 0' }}>
                  <div style={{ color: 'var(--accent-secondary)', marginBottom: '1rem' }}>
                    <MessageCircle size={56} style={{ margin: '0 auto' }} />
                  </div>
                  <h3 style={{ fontSize: '1.6rem', marginBottom: '0.75rem' }}>One last step</h3>
                  <p style={{ color: 'var(--text-secondary)' }}>
                    Your message is ready in WhatsApp. Press send there and it will reach our studio.
                  </p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0.75rem', marginTop: '1.5rem' }}>
                  <a href={whatsappUrl} target="_blank" rel="noopener noreferrer" className="cta-button">
                    Open WhatsApp again
                  </a>
                  <button type="button" className="outline-button" onClick={() => setSubmitted(false)}>
                    Edit message
                  </button>
                  </div>
                </div>
              )}
            </div>

            <div className="contact-info-list" style={{ padding: '1rem 0' }}>
              <div className="info-item">
                <div className="info-icon">
                  <Phone size={22} />
                </div>
                <div className="info-content">
                  <h4>Direct Inquiry</h4>
                  <a href="tel:+233546379235">+233 54 637 9235</a>
                </div>
              </div>

              <div className="info-item">
                <div className="info-icon">
                  <Mail size={22} />
                </div>
                <div className="info-content">
                  <h4>Email Us</h4>
                  <a href="mailto:info@butterflyeffectconcepts.com">info@butterflyeffectconcepts.com</a>
                </div>
              </div>

              <div className="info-item">
                <div className="info-icon">
                  <MapPin size={22} />
                </div>
                <div className="info-content">
                  <h4>Studio Address</h4>
                  <p>Adenta Housing Down, Ala Adjetey St, Accra, Ghana</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
