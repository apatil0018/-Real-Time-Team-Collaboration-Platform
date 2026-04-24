'use strict';

// ── STATE ──
let activeChannelId = CHANNELS[0]?.id || null;
let ws = null;
let typingTimer = null;
let isTyping = false;
const TASK_STATUSES = ['todo','inprogress','review','done'];
const STATUS_LABELS = { todo:'To Do', inprogress:'In Progress', review:'In Review', done:'Done' };

// ── ELEMENTS ──
const chatMessages = document.getElementById('chatMessages');
const chatInput    = document.getElementById('chatInput');
const sendBtn      = document.getElementById('sendBtn');
const typingEl     = document.getElementById('typingIndicator');
const channelName  = document.getElementById('currentChannelName');
const welcomeChEl  = document.getElementById('welcomeChannel');
const emojiBtn     = document.getElementById('emojiBtn');
const emojiPicker  = document.getElementById('emojiPicker');
const tasksPanel   = document.getElementById('tasksPanel');
const toggleTasks  = document.getElementById('toggleTasks');

// Initialise kanban columns
TASK_STATUSES.forEach(s => {
  let col = document.getElementById(`col-${s}`);
  if (!col) {
    // build from template data if the view injected them
  }
});

// ── WEBSOCKET ──
function connectWS(channelId) {
  if (ws) ws.close();
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  ws = new WebSocket(`${proto}://${location.host}/ws/chat/${channelId}/`);

  ws.onopen = () => {
    chatInput.placeholder = `Message #${activeChannelName()}`;
    chatInput.disabled = false;
  };

  ws.onmessage = (e) => {
    const data = JSON.parse(e.data);
    if (data.type === 'chat_message') {
      appendMessage(data);
    } else if (data.type === 'typing_indicator') {
      showTyping(data);
    }
  };

  ws.onclose = () => {
    chatInput.disabled = true;
    chatInput.placeholder = 'Reconnecting…';
    setTimeout(() => connectWS(channelId), 2000);
  };
}

function activeChannelName() {
  return channelName.textContent.trim();
}

// ── SEND MESSAGE ──
function sendMessage() {
  const text = chatInput.value.trim();
  if (!text || !ws || ws.readyState !== WebSocket.OPEN) return;
  ws.send(JSON.stringify({ type: 'message', content: text }));
  chatInput.value = '';
  stopTyping();
}

sendBtn.addEventListener('click', sendMessage);
chatInput.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
});

// ── TYPING INDICATOR ──
chatInput.addEventListener('input', () => {
  if (!isTyping) {
    isTyping = true;
    ws?.send(JSON.stringify({ type: 'typing', is_typing: true }));
  }
  clearTimeout(typingTimer);
  typingTimer = setTimeout(stopTyping, 1500);
});

function stopTyping() {
  if (isTyping) {
    isTyping = false;
    ws?.send(JSON.stringify({ type: 'typing', is_typing: false }));
  }
  clearTimeout(typingTimer);
}

const typingUsers = {};
function showTyping(data) {
  if (data.is_typing) {
    typingUsers[data.user_id] = data.display_name;
  } else {
    delete typingUsers[data.user_id];
  }
  const names = Object.values(typingUsers);
  if (names.length === 0) { typingEl.textContent = ''; }
  else if (names.length === 1) { typingEl.textContent = `${names[0]} is typing…`; }
  else { typingEl.textContent = `${names.join(', ')} are typing…`; }
}

// ── RENDER MESSAGE ──
function appendMessage(data) {
  // Remove welcome screen on first real message
  const welcome = chatMessages.querySelector('.chat-welcome');
  if (welcome) welcome.remove();

  const isOwn = data.author_id === CURRENT_USER.id;
  const div = document.createElement('div');
  div.className = `chat-msg${isOwn ? ' own-msg' : ''}`;
  div.dataset.id = data.message_id;
  div.innerHTML = `
    <div class="msg-avatar" style="background:${data.author_color}">${data.author_initials}</div>
    <div class="msg-body">
      <div class="msg-meta">
        <span class="msg-author">${escHtml(data.author_name)}</span>
        <span class="msg-time">${data.timestamp}</span>
      </div>
      <p class="msg-text${isOwn ? ' own' : ''}">${escHtml(data.content)}</p>
    </div>
  `;
  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ── LOAD HISTORY ──
async function loadMessages(channelId) {
  chatMessages.innerHTML = `<div class="chat-welcome">
    <div class="welcome-icon">#</div>
    <h3>Loading messages…</h3>
  </div>`;
  try {
    const res = await fetch(`/chat/channel/${channelId}/messages/`);
    const data = await res.json();
    chatMessages.innerHTML = '';
    if (data.messages.length === 0) {
      chatMessages.innerHTML = `<div class="chat-welcome">
        <div class="welcome-icon">#</div>
        <h3>Welcome to #${escHtml(data.channel_name)}</h3>
        <p>This is the beginning of the channel. Say hello!</p>
      </div>`;
    }
    data.messages.forEach(m => appendMessage({
      message_id: m.id, content: m.content,
      author_id: '', author_name: m.author_name,
      author_initials: m.author_initials, author_color: m.author_color,
      timestamp: m.timestamp,
    }));
  } catch(e) {
    chatMessages.innerHTML = '<div class="chat-welcome"><p style="color:var(--red)">Failed to load messages.</p></div>';
  }
}

// ── CHANNEL SWITCHING ──
document.getElementById('channelList')?.addEventListener('click', e => {
  const btn = e.target.closest('.channel-item');
  if (!btn) return;
  document.querySelectorAll('.channel-item').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  activeChannelId = btn.dataset.channelId;
  const name = btn.dataset.channelName;
  channelName.textContent = name;
  if (welcomeChEl) welcomeChEl.textContent = name;
  chatInput.placeholder = `Message #${name}`;
  loadMessages(activeChannelId);
  connectWS(activeChannelId);
  loadTasks();
});

// ── EMOJI PICKER ──
emojiBtn?.addEventListener('click', e => {
  e.stopPropagation();
  emojiPicker?.classList.toggle('open');
});
emojiPicker?.addEventListener('click', e => {
  const btn = e.target.closest('.ep-emoji');
  if (btn) {
    chatInput.value += btn.dataset.emoji;
    chatInput.focus();
    emojiPicker.classList.remove('open');
  }
});
document.addEventListener('click', () => emojiPicker?.classList.remove('open'));

// ── TASKS PANEL TOGGLE ──
toggleTasks?.addEventListener('click', () => {
  tasksPanel.classList.toggle('collapsed');
  toggleTasks.classList.toggle('active');
});

// ── LOAD TASKS ──
async function loadTasks() {
  try {
    const res = await fetch(`/tasks/workspace/${WORKSPACE_SLUG}/tasks/`);
    const data = await res.json();
    renderKanban(data.tasks);
  } catch(e) { console.error('Tasks load error', e); }
}

function renderKanban(tasks) {
  TASK_STATUSES.forEach(s => {
    const col = document.getElementById(`col-${s}`);
    const countEl = document.getElementById(`count-${s}`);
    if (col) col.innerHTML = '';
    const colTasks = tasks.filter(t => t.status === s);
    if (countEl) countEl.textContent = colTasks.length;
    colTasks.forEach(t => {
      const card = buildTaskCard(t);
      col?.appendChild(card);
    });
  });
}

function buildTaskCard(t) {
  const div = document.createElement('div');
  div.className = 'task-card';
  div.dataset.id = t.id;
  div.innerHTML = `
    <div class="task-card-header">
      <span class="task-card-title">${escHtml(t.title)}</span>
      <span class="task-card-priority" style="background:${t.priority_color}22;color:${t.priority_color}">${t.priority}</span>
    </div>
    <div class="task-card-footer">
      ${t.assignee_initials ? `<div class="task-card-assignee" style="background:${t.assignee_color}" title="${escHtml(t.assignee)}">${t.assignee_initials}</div>` : ''}
      ${t.due_date ? `<span style="font-size:0.65rem;color:var(--text-3);font-family:var(--mono)">${t.due_date}</span>` : ''}
    </div>
  `;
  // cycle status on click
  div.addEventListener('click', () => cycleTaskStatus(t, div));
  return div;
}

async function cycleTaskStatus(t, el) {
  const idx = TASK_STATUSES.indexOf(t.status);
  const next = TASK_STATUSES[(idx + 1) % TASK_STATUSES.length];
  try {
    await fetch(`/tasks/${t.id}/update/`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CSRF_TOKEN },
      body: JSON.stringify({ status: next }),
    });
    t.status = next;
    loadTasks();
  } catch(e) { console.error(e); }
}

// ── CREATE CHANNEL ──
document.getElementById('openAddChannel')?.addEventListener('click', () => openModal('addChannelModal'));
document.getElementById('closeAddChannel')?.addEventListener('click', () => closeModal('addChannelModal'));
document.getElementById('addChannelModal')?.addEventListener('click', e => { if (e.target === e.currentTarget) closeModal('addChannelModal'); });

document.getElementById('createChannelBtn')?.addEventListener('click', async () => {
  const name = document.getElementById('newChannelName').value.trim();
  if (!name) return;
  try {
    const res = await fetch(`/chat/workspace/${WORKSPACE_SLUG}/channel/create/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CSRF_TOKEN },
      body: JSON.stringify({ name }),
    });
    const data = await res.json();
    if (data.id) {
      // Add to channel list
      const list = document.getElementById('channelList');
      const btn = document.createElement('button');
      btn.className = 'channel-item';
      btn.dataset.channelId = data.id;
      btn.dataset.channelName = data.name;
      btn.innerHTML = `<span class="ch-hash">#</span><span class="ch-name">${escHtml(data.name)}</span><span class="ch-count">0</span>`;
      list.appendChild(btn);
      closeModal('addChannelModal');
      document.getElementById('newChannelName').value = '';
    }
  } catch(e) { console.error(e); }
});

// ── CREATE TASK ──
document.getElementById('openAddTask')?.addEventListener('click', () => openModal('addTaskModal'));
document.getElementById('closeAddTask')?.addEventListener('click', () => closeModal('addTaskModal'));
document.getElementById('addTaskModal')?.addEventListener('click', e => { if (e.target === e.currentTarget) closeModal('addTaskModal'); });

document.getElementById('createTaskBtn')?.addEventListener('click', async () => {
  const title = document.getElementById('newTaskTitle').value.trim();
  const priority = document.getElementById('newTaskPriority').value;
  const status = document.getElementById('newTaskStatus').value;
  if (!title) return;
  try {
    const res = await fetch(`/tasks/workspace/${WORKSPACE_SLUG}/tasks/create/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CSRF_TOKEN },
      body: JSON.stringify({ title, priority, status }),
    });
    const data = await res.json();
    if (data.id) {
      closeModal('addTaskModal');
      document.getElementById('newTaskTitle').value = '';
      loadTasks();
    }
  } catch(e) { console.error(e); }
});

// ── MODAL HELPERS ──
function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

// ── UTILS ──
function escHtml(str) {
  return String(str)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;')
    .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── INIT ──
if (activeChannelId) {
  loadMessages(activeChannelId);
  connectWS(activeChannelId);
}
loadTasks();
