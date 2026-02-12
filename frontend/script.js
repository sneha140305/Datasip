// ============================================
// DataSip 2.0 - Complete Backend Integration
// ============================================

const API_BASE_URL = 'http://localhost:8000/api/v2';

const app = {
  isProcessing: false,
  currentTrack: 'python',
  conversationHistory: [],
  currentAssessment: null,
  currentQuestion: 0
};

document.addEventListener('DOMContentLoaded', () => {
  initializeApp();
});

function initializeApp() {
  setupEventListeners();
  checkBackendConnection();
  initMermaid();
  addBotMessage(
    'Welcome to DataSip! 🎓\n\nTell me what you are learning today or paste a problem you are stuck on. Pick a learning track above, and I will be your tutor for the next 30 minutes.'
  );
}

// ========== MERMAID INIT ==========
function initMermaid() {
  if (window.mermaid) {
    mermaid.initialize({ startOnLoad: false, theme: 'dark' });
  }
}

// ========== EVENT LISTENERS ==========
function setupEventListeners() {
  const sendBtn = document.getElementById('sendBtn');
  const messageInput = document.getElementById('messageInput');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebarCollapsible = document.getElementById('sidebarCollapsible');
  const modeButtonsEl = document.getElementById('modeButtons');

  // Chat send
  sendBtn.addEventListener('click', sendMessage);

  messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Auto resize textarea
  messageInput.addEventListener('input', function () {
    this.style.height = 'auto';
    this.style.height = Math.min(this.scrollHeight, 120) + 'px';
  });

  // Tracks
  document.querySelectorAll('.track-btn').forEach((btn) => {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.track-btn').forEach((b) => b.classList.remove('active'));
      this.classList.add('active');
      app.currentTrack = this.dataset.track;
      addBotMessage(
        `Great! You selected **${this.textContent.trim()}**.\n\nNow tell me what specific topic you want to learn or what problem you need help with.`
      );
    });
  });

  // Sidebar modes (only visual + header chip)
  modeButtonsEl.addEventListener('click', (event) => {
    const btn = event.target.closest('.mode-btn');
    if (!btn) return;
    const mode = btn.getAttribute('data-mode');
    if (!mode) return;
    setActiveMode(mode);
  });

  // Feature buttons -> open modals + backend
  document.getElementById('assessmentBtn').addEventListener('click', openAssessmentModal);
  document.getElementById('flashcardBtn').addEventListener('click', openFlashcardModal);
  document.getElementById('pathBtn').addEventListener('click', openPathModal);
  document.getElementById('conceptBtn').addEventListener('click', openConceptModal);
  document.getElementById('explorerBtn').addEventListener('click', openExplorerModal);

  // Voice + Clear
  document.getElementById('voiceBtn').addEventListener('click', () => {
    alert('🎤 Voice input feature coming soon!');
  });

  document.getElementById('clearBtn').addEventListener('click', () => {
    if (confirm('Clear all chat messages?')) {
      document.getElementById('chatMessages').innerHTML = '';
      app.conversationHistory = [];
      addBotMessage('Chat cleared! How can I help you learn today?');
    }
  });

  // Sidebar collapse (mobile)
  sidebarToggle.addEventListener('click', () => {
    sidebarCollapsible.classList.toggle('open');
  });

  // Close modals on background or close button click
  document.querySelectorAll('.modal-overlay').forEach((overlay) => {
    overlay.addEventListener('click', (e) => {
      if (e.target.classList.contains('modal-overlay') || e.target.hasAttribute('data-modal-close')) {
        overlay.classList.remove('active');
      }
    });
  });

  // Init textarea size
  messageInput.style.height = 'auto';
}

// ========== MODE CHIP / HEADER ==========
function setActiveMode(mode) {
  const activeModeChipEl = document.getElementById('activeModeChip');
  const sessionHintEl = document.getElementById('sessionHint');
  const modeButtonsEl = document.getElementById('modeButtons');

  const btns = modeButtonsEl.querySelectorAll('.mode-btn');
  btns.forEach((btn) => {
    const btnMode = btn.getAttribute('data-mode');
    btn.classList.toggle('active', btnMode === mode || (mode === 'chat' && btnMode === 'chat'));
  });

  let label = 'Core chat';
  if (mode === 'assessment') label = 'Assessment';
  else if (mode === 'flashcards') label = 'Flashcards';
  else if (mode === 'conceptMap') label = 'Concept map';
  else if (mode === 'learningPath') label = 'Learning path';
  else if (mode === 'topicExplorer') label = 'Topic explorer';

  activeModeChipEl.textContent = `Mode: ${label}`;
  sessionHintEl.textContent = mode === 'chat' ? 'New session' : `Focused on: ${label}`;
}

// ========== BACKEND CONNECTION ==========
async function checkBackendConnection() {
  const pingStarted = performance.now();
  try {
    // Try dedicated health endpoint first
    const response = await fetch(API_BASE_URL + '/health');
    const elapsed = Math.round(performance.now() - pingStarted);
    if (response.ok) {
      updateStatus('Connected to backend', 'online', elapsed);
      return;
    }
    // Fallback to OPTIONS /chat
    const resChat = await fetch(API_BASE_URL + '/chat', { method: 'OPTIONS' });
    const elapsed2 = Math.round(performance.now() - pingStarted);
    if (resChat.ok) {
      updateStatus('Connected (chat)', 'online', elapsed2);
    } else {
      updateStatus('Backend error', 'offline');
    }
  } catch (error) {
    updateStatus('Backend offline - Start: python main.py', 'offline');
  }
}

function updateStatus(text, status, latency) {
  const statusText = document.getElementById('statusText');
  const statusDot = document.querySelector('.status-dot');
  const latencyText = document.getElementById('latencyText');

  statusText.textContent = text;
  latencyText.textContent = latency != null ? `${latency} ms` : '- ms';

  statusDot.classList.remove('online', 'offline');
  statusDot.classList.add(status);
}

// ========== MESSAGE HANDLING ==========
function addBotMessage(text) {
  const messagesDiv = document.getElementById('chatMessages');
  const messageDiv = document.createElement('div');
  messageDiv.className = 'message-row bot';

  const bubble = document.createElement('div');
  bubble.className = 'message-bubble';

  const roleLabel = document.createElement('div');
  roleLabel.className = 'message-role-label';
  roleLabel.textContent = 'Datasip tutor';

  const content = document.createElement('div');
  content.innerHTML = formatMarkdown(text);

  const meta = document.createElement('div');
  meta.className = 'message-meta';
  meta.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  bubble.appendChild(roleLabel);
  bubble.appendChild(content);
  bubble.appendChild(meta);
  messageDiv.appendChild(bubble);

  messagesDiv.appendChild(messageDiv);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function addUserMessage(text) {
  const messagesDiv = document.getElementById('chatMessages');
  const messageDiv = document.createElement('div');
  messageDiv.className = 'message-row user';

  const bubble = document.createElement('div');
  bubble.className = 'message-bubble';

  const roleLabel = document.createElement('div');
  roleLabel.className = 'message-role-label';
  roleLabel.textContent = 'You';

  const content = document.createElement('div');
  content.textContent = text;

  const meta = document.createElement('div');
  meta.className = 'message-meta';
  meta.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  bubble.appendChild(roleLabel);
  bubble.appendChild(content);
  bubble.appendChild(meta);
  messageDiv.appendChild(bubble);

  messagesDiv.appendChild(messageDiv);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function formatMarkdown(text) {
  let html = escapeHtml(text);

  // Bold: **text**
  html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

  // Italic: *text*
  html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

  // Headers
  html = html.replace(/^### (.*?)$/gm, '<h3>$1</h3>');
  html = html.replace(/^## (.*?)$/gm, '<h2>$1</h2>');
  html = html.replace(/^# (.*?)$/gm, '<h1>$1</h1>');

  // Code blocks
  html = html.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');

  // Inline code
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

  // Unordered lists
  html = html.replace(/^\s*[-*]\s+(.*?)$/gm, '<li>$1</li>');
  html = html.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');

  // Ordered lists
  html = html.replace(/^\s*\d+\.\s+(.*?)$/gm, '<li>$1</li>');
  html = html.replace(/(<li>.*<\/li>)/s, '<ol>$1</ol>');

  // Line breaks
  html = html.replace(/\n/g, '<br>');

  return html;
}

function escapeHtml(text) {
  const map = {
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;'
  };
  return text.replace(/[&<>"']/g, (m) => map[m]);
}

// ========== SEND MESSAGE TO BACKEND ==========
async function sendMessage() {
  if (app.isProcessing) return;

  const input = document.getElementById('messageInput');
  const text = input.value.trim();

  if (!text) return;

  app.isProcessing = true;
  document.getElementById('sendBtn').disabled = true;

  addUserMessage(text);
  input.value = '';
  input.style.height = 'auto';

  setTyping(true);

  try {
    const response = await fetch(API_BASE_URL + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: text,
        context: {
          history: app.conversationHistory.slice(-5),
          track: app.currentTrack
        }
      })
    });

    const data = await response.json();

    if (data.error) {
      addBotMessage('❌ Error: ' + data.error);
    } else {
      const replyText = data.response || data.message || 'No response received';
      addBotMessage(replyText);
      app.conversationHistory.push({ role: 'user', content: text });
      app.conversationHistory.push({ role: 'assistant', content: replyText });
    }
  } catch (error) {
    addBotMessage(
      '❌ Error: Could not connect to backend. Make sure it\'s running on http://localhost:8000'
    );
    console.error('API Error:', error);
  } finally {
    app.isProcessing = false;
    document.getElementById('sendBtn').disabled = false;
    setTyping(false);
    input.focus();
  }
}

function setTyping(on) {
  const typingIndicator = document.getElementById('typingIndicator');
  typingIndicator.style.display = on ? 'flex' : 'none';
}

// ========== ASSESSMENT MODAL ==========
function openAssessmentModal() {
  const subject = prompt('What subject do you want to be assessed on?', 'General Knowledge');
  if (!subject) return;

  const container = document.getElementById('assessmentContainer');
  container.innerHTML = '<p>Generating assessment questions...</p>';
  document.getElementById('assessmentModal').classList.add('active');

  generateAssessment(subject);
}

async function generateAssessment(subject) {
  const promptText = `Generate exactly 5 multiple choice questions about ${subject}. Format each question EXACTLY like this:

Q: [Question text]
A) [Option 1]
B) [Option 2]
C) [Option 3]
D) [Option 4]
Answer: [A/B/C/D]

Separate questions with a blank line.`;

  try {
    const response = await fetch(API_BASE_URL + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: promptText, context: {} })
    });

    const data = await response.json();
    const questions = parseAssessmentQuestions(data.response || data.message || '');

    if (questions.length === 0) {
      document.getElementById('assessmentContainer').innerHTML =
        '<p>Could not parse questions. Please try again.</p>';
      return;
    }

    app.currentAssessment = {
      subject: subject,
      questions: questions,
      answers: [],
      score: 0
    };
    app.currentQuestion = 0;

    displayAssessmentQuestion();
  } catch (error) {
    document.getElementById('assessmentContainer').innerHTML =
      '<p>Error generating assessment.</p>';
    console.error(error);
  }
}

function parseAssessmentQuestions(text) {
  const questions = [];
  const lines = text.split('\n');
  let currentQ = null;

  for (let line of lines) {
    line = line.trim();

    if (line.startsWith('Q:')) {
      if (currentQ && currentQ.options.length === 4) {
        questions.push(currentQ);
      }
      currentQ = { text: line.replace(/^Q:\s*/, ''), options: [], correct: '' };
    } else if (line.match(/^[A-D]\)/)) {
      if (currentQ) {
        currentQ.options.push(line.replace(/^[A-D]\)\s*/, ''));
      }
    } else if (line.startsWith('Answer:')) {
      if (currentQ) {
        currentQ.correct = line.replace(/^Answer:\s*/, '').trim();
      }
    }
  }

  if (currentQ && currentQ.options.length === 4) {
    questions.push(currentQ);
  }

  return questions;
}

function displayAssessmentQuestion() {
  const q = app.currentAssessment.questions[app.currentQuestion];
  const progress =
    ((app.currentQuestion + 1) / app.currentAssessment.questions.length) * 100;

  let optionsHtml = '';
  q.options.forEach((opt, i) => {
    const key = String.fromCharCode(65 + i);
    optionsHtml += `<div class="option-item" onclick="submitAssessmentAnswer('${key}')">${key}) ${escapeHtml(
      opt
    )}</div>`;
  });

  const html = `
    <div class="assessment-wrapper">
      <div class="progress-bar">
        <div class="progress-fill" style="width: ${progress}%"></div>
      </div>
      <p style="color: #999; font-size: 13px;">Question ${
        app.currentQuestion + 1
      } of ${app.currentAssessment.questions.length}</p>
      <div class="question-text">${escapeHtml(q.text)}</div>
      <div class="options-list">${optionsHtml}</div>
    </div>
  `;

  document.getElementById('assessmentContainer').innerHTML = html;
}

function submitAssessmentAnswer(ans) {
  const q = app.currentAssessment.questions[app.currentQuestion];

  if (ans === q.correct) {
    app.currentAssessment.score++;
  }

  app.currentAssessment.answers.push(ans);
  app.currentQuestion++;

  if (app.currentQuestion < app.currentAssessment.questions.length) {
    displayAssessmentQuestion();
  } else {
    showAssessmentResults();
  }
}

function showAssessmentResults() {
  const score = app.currentAssessment.score;
  const total = app.currentAssessment.questions.length;
  const percentage = (score / total) * 100;

  const message =
    percentage >= 80
      ? '🌟 Excellent work!'
      : percentage >= 60
      ? '👍 Good effort!'
      : '📚 Keep practicing!';

  const html = `
    <div style="text-align: center;">
      <h3>Assessment Complete!</h3>
      <p style="font-size: 18px; margin: 15px 0;"><strong>Score: ${score}/${total}</strong></p>
      <p style="font-size: 16px; margin: 15px 0; color: ${percentage >= 60 ? '#e0b57a' : '#ff4b81'};">
        ${percentage.toFixed(1)}%
      </p>
      <p>${message}</p>
      <button class="option-item" style="margin-top: 20px; width: 100%;" onclick="closeModal('assessmentModal')">
        Close
      </button>
    </div>
  `;

  document.getElementById('assessmentContainer').innerHTML = html;
}

// ========== FLASHCARD MODAL ==========
function openFlashcardModal() {
  const topic = prompt('What topic would you like flashcards for?', 'General Knowledge');
  if (!topic) return;

  const count = prompt('How many flashcards?', '5') || '5';
  const container = document.getElementById('flashcardContainer');
  container.innerHTML = '<p>Generating flashcards...</p>';
  document.getElementById('flashcardModal').classList.add('active');

  generateFlashcards(topic, count);
}

async function generateFlashcards(topic, count) {
  const promptText = `Generate exactly ${count} flashcard Q&A pairs about ${topic}. Format each pair EXACTLY like this:

Q: [Question]
A: [Answer]

Separate pairs with a blank line.`;

  try {
    const response = await fetch(API_BASE_URL + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: promptText, context: {} })
    });

    const data = await response.json();
    const cards = parseFlashcards(data.response || data.message || '');
    displayFlashcards(cards);
  } catch (error) {
    document.getElementById('flashcardContainer').innerHTML =
      '<p>Error generating flashcards.</p>';
    console.error(error);
  }
}

function parseFlashcards(text) {
  const cards = [];
  const lines = text.split('\n');
  let card = null;

  for (let line of lines) {
    line = line.trim();

    if (line.startsWith('Q:')) {
      if (card && card.question && card.answer) {
        cards.push(card);
      }
      card = { question: line.replace(/^Q:\s*/, ''), answer: '' };
    } else if (line.startsWith('A:') && card) {
      card.answer = line.replace(/^A:\s*/, '');
    }
  }

  if (card && card.question && card.answer) {
    cards.push(card);
  }

  return cards;
}

function displayFlashcards(cards) {
  if (!cards.length) {
    document.getElementById('flashcardContainer').innerHTML =
      '<p>Could not parse flashcards. Please try again.</p>';
    return;
  }

  let html = '<div class="flashcard-grid">';

  cards.forEach((card) => {
    html += `
      <div class="flashcard" onclick="this.classList.toggle('flipped')">
        <div class="flashcard-inner">
          <div class="flashcard-front">
            <span>${escapeHtml(card.question)}</span>
          </div>
          <div class="flashcard-back">
            <span>${escapeHtml(card.answer)}</span>
          </div>
        </div>
      </div>
    `;
  });

  html += '</div>';
  document.getElementById('flashcardContainer').innerHTML = html;
}

// ========== LEARNING PATH MODAL ==========
function openPathModal() {
  const subject = prompt('What subject would you like a learning path for?', 'General Knowledge');
  if (!subject) return;

  const level = prompt('Your level (Beginner/Intermediate/Advanced)?', 'Beginner');
  const container = document.getElementById('pathContainer');
  container.innerHTML = '<p>Generating learning path...</p>';
  document.getElementById('pathModal').classList.add('active');

  generatePath(subject, level);
}

async function generatePath(subject, level) {
  const promptText = `Create a detailed learning path for ${subject} at ${level} level. Include 6-8 milestones with:
- Title
- Description
- Duration
- Key topics

Format clearly with markdown.`;

  try {
    const response = await fetch(API_BASE_URL + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: promptText, context: {} })
    });

    const data = await response.json();
    document.getElementById('pathContainer').innerHTML = formatMarkdown(
      data.response || data.message || ''
    );
  } catch (error) {
    document.getElementById('pathContainer').innerHTML =
      '<p>Error generating learning path.</p>';
    console.error(error);
  }
}

// ========== CONCEPT MAP MODAL ==========
function openConceptModal() {
  const topic = prompt('What topic would you like a concept map for?', 'General Knowledge');
  if (!topic) return;

  const container = document.getElementById('conceptContainer');
  container.innerHTML = '<p>Generating concept map...</p>';
  document.getElementById('conceptModal').classList.add('active');

  generateConceptMap(topic);
}

async function generateConceptMap(topic) {
  const promptText = `Create a concept map for ${topic} using Mermaid.js graph TD syntax. Format it like:
\`\`\`mermaid
graph TD
    A["${topic}"] --> B["Concept 1"]
    A --> C["Concept 2"]
    B --> D["Detail"]
\`\`\`

Make it educational with clear relationships.`;

  try {
    const response = await fetch(API_BASE_URL + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: promptText, context: {} })
    });

    const data = await response.json();
    const raw = data.response || data.message || '';
    const mermaidCode = raw.match(/```mermaid\n([\s\S]*?)```/);

    if (mermaidCode) {
      const id = 'mermaid-' + Date.now();
      const html = `
        <div class="mermaid-wrapper">
          <div class="mermaid" id="${id}">
${mermaidCode[1]}
          </div>
        </div>
      `;
      document.getElementById('conceptContainer').innerHTML = html;

      setTimeout(() => {
        if (window.mermaid) {
          mermaid.run({ querySelector: '#' + id });
        }
      }, 100);
    } else {
      document.getElementById('conceptContainer').innerHTML = formatMarkdown(raw);
    }
  } catch (error) {
    document.getElementById('conceptContainer').innerHTML =
      '<p>Error generating concept map.</p>';
    console.error(error);
  }
}

// ========== TOPIC EXPLORER MODAL ==========
function openExplorerModal() {
  const topic = prompt('What topic would you like to explore?', 'General Knowledge');
  if (!topic) return;

  const container = document.getElementById('explorerContainer');
  container.innerHTML = '<p>Loading topic overview...</p>';
  document.getElementById('explorerModal').classList.add('active');

  generateTopicOverview(topic);
}

async function generateTopicOverview(topic) {
  const promptText = `Provide a comprehensive overview of ${topic} covering:
1. **What it is** - Brief explanation
2. **Why it matters** - Relevance and importance
3. **Key concepts** - Main ideas to understand
4. **Real-world applications** - Practical uses
5. **Getting started** - First steps to learn

Use clear formatting with headers and bullet points.`;

  try {
    const response = await fetch(API_BASE_URL + '/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: promptText, context: {} })
    });

    const data = await response.json();
    document.getElementById('explorerContainer').innerHTML = formatMarkdown(
      data.response || data.message || ''
    );
  } catch (error) {
    document.getElementById('explorerContainer').innerHTML =
      '<p>Error loading topic overview.</p>';
    console.error(error);
  }
}

// ========== MODAL HELPER ==========
function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove('active');
}
