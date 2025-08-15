import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const statusOptions = [
  { value: 'todo', label: 'To Do', className: 'status-todo' },
  { value: 'in_progress', label: 'In Progress', className: 'status-in_progress' },
  { value: 'completed', label: 'Completed', className: 'status-completed' },
  { value: 'cancelled', label: 'Cancelled', className: 'status-cancelled' }
];

function App() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [editingTask, setEditingTask] = useState(null);

  // Form state
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    due_date: '',
    status: 'todo'
  });

  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/tasks`);
      setTasks(response.data.tasks);
      setError('');
    } catch (err) {
      setError('Failed to fetch tasks');
      console.error('Error fetching tasks:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingTask) {
        await axios.put(`${API_BASE_URL}/tasks/${editingTask.id}`, formData);
      } else {
        await axios.post(`${API_BASE_URL}/tasks`, formData);
      }
      
      resetForm();
      fetchTasks();
    } catch (err) {
      setError(editingTask ? 'Failed to update task' : 'Failed to create task');
      console.error('Error submitting task:', err);
    }
  };

  const handleEdit = (task) => {
    setEditingTask(task);
    setFormData({
      title: task.title,
      description: task.description || '',
      due_date: task.due_date.split('T')[0] + 'T' + task.due_date.split('T')[1].split('.')[0],
      status: task.status
    });
    setShowCreateForm(true);
  };

  const handleDelete = async (taskId) => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        await axios.delete(`${API_BASE_URL}/tasks/${taskId}`);
        fetchTasks();
      } catch (err) {
        setError('Failed to delete task');
        console.error('Error deleting task:', err);
      }
    }
  };

  const handleStatusUpdate = async (taskId, newStatus) => {
    try {
      await axios.patch(`${API_BASE_URL}/tasks/${taskId}/status`, { status: newStatus });
      fetchTasks();
    } catch (err) {
      setError('Failed to update task status');
      console.error('Error updating status:', err);
    }
  };

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      due_date: '',
      status: 'todo'
    });
    setEditingTask(null);
    setShowCreateForm(false);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
  };

  const getStatusInfo = (status) => {
    return statusOptions.find(option => option.value === status) || statusOptions[0];
  };

  const isOverdue = (dueDateString) => {
    return new Date(dueDateString) < new Date();
  };

  return (
    <div className="container mt-4">
      {/* Header */}
      <div className="row mb-4">
        <div className="col">
          <h1 className="display-4 text-primary">HMCTS Task Management</h1>
          <p className="lead">Manage your caseworker tasks efficiently</p>
        </div>
      </div>

      {/* Error Alert */}
      {error && (
        <div className="alert alert-danger alert-dismissible fade show" role="alert">
          {error}
          <button 
            type="button" 
            className="btn-close" 
            onClick={() => setError('')}
          ></button>
        </div>
      )}

      {/* Create Task Button */}
      <div className="row mb-3">
        <div className="col">
          <button
            className="btn btn-primary"
            onClick={() => setShowCreateForm(!showCreateForm)}
          >
            {showCreateForm ? 'Cancel' : 'Create New Task'}
          </button>
        </div>
      </div>

      {/* Create/Edit Task Form */}
      {showCreateForm && (
        <div className="row mb-4">
          <div className="col-md-8">
            <div className="card">
              <div className="card-header">
                <h5 className="mb-0">
                  {editingTask ? 'Edit Task' : 'Create New Task'}
                </h5>
              </div>
              <div className="card-body">
                <form onSubmit={handleSubmit}>
                  <div className="mb-3">
                    <label htmlFor="title" className="form-label">Title *</label>
                    <input
                      type="text"
                      className="form-control"
                      id="title"
                      name="title"
                      value={formData.title}
                      onChange={handleInputChange}
                      required
                      maxLength={200}
                    />
                  </div>
                  
                  <div className="mb-3">
                    <label htmlFor="description" className="form-label">Description</label>
                    <textarea
                      className="form-control"
                      id="description"
                      name="description"
                      rows="3"
                      value={formData.description}
                      onChange={handleInputChange}
                      maxLength={1000}
                    ></textarea>
                  </div>
                  
                  <div className="mb-3">
                    <label htmlFor="due_date" className="form-label">Due Date & Time *</label>
                    <input
                      type="datetime-local"
                      className="form-control"
                      id="due_date"
                      name="due_date"
                      value={formData.due_date}
                      onChange={handleInputChange}
                      required
                    />
                  </div>
                  
                  <div className="mb-3">
                    <label htmlFor="status" className="form-label">Status</label>
                    <select
                      className="form-select"
                      id="status"
                      name="status"
                      value={formData.status}
                      onChange={handleInputChange}
                    >
                      {statusOptions.map(option => (
                        <option key={option.value} value={option.value}>
                          {option.label}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div className="d-flex gap-2">
                    <button type="submit" className="btn btn-success">
                      {editingTask ? 'Update Task' : 'Create Task'}
                    </button>
                    <button 
                      type="button" 
                      className="btn btn-secondary"
                      onClick={resetForm}
                    >
                      Cancel
                    </button>
                  </div>
                </form>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tasks List */}
      <div className="row">
        <div className="col">
          <h3>Tasks ({tasks.length})</h3>
          
          {loading ? (
            <div className="loading-spinner">
              <div className="spinner-border text-primary" role="status">
                <span className="visually-hidden">Loading...</span>
              </div>
            </div>
          ) : tasks.length === 0 ? (
            <div className="alert alert-info">
              <h4>No tasks found</h4>
              <p>Create your first task to get started!</p>
            </div>
          ) : (
            <div className="row">
              {tasks.map(task => {
                const statusInfo = getStatusInfo(task.status);
                const overdue = isOverdue(task.due_date) && task.status !== 'completed';
                
                return (
                  <div key={task.id} className="col-md-6 col-lg-4 mb-3">
                    <div className={`card task-card h-100 ${overdue ? 'border-danger' : ''}`}>
                      <div className="card-header d-flex justify-content-between align-items-center">
                        <span className={`badge status-badge ${statusInfo.className}`}>
                          {statusInfo.label}
                        </span>
                        {overdue && (
                          <span className="badge bg-danger">Overdue</span>
                        )}
                      </div>
                      
                      <div className="card-body">
                        <h5 className="card-title">{task.title}</h5>
                        {task.description && (
                          <p className="card-text text-muted small">
                            {task.description}
                          </p>
                        )}
                        <p className="card-text">
                          <small className="text-muted">
                            Due: {formatDate(task.due_date)}
                          </small>
                        </p>
                      </div>
                      
                      <div className="card-footer">
                        <div className="d-flex gap-2 mb-2">
                          <button
                            className="btn btn-outline-primary btn-sm"
                            onClick={() => handleEdit(task)}
                          >
                            Edit
                          </button>
                          <button
                            className="btn btn-outline-danger btn-sm"
                            onClick={() => handleDelete(task.id)}
                          >
                            Delete
                          </button>
                        </div>
                        
                        <div className="dropdown">
                          <button
                            className="btn btn-outline-secondary btn-sm dropdown-toggle"
                            type="button"
                            data-bs-toggle="dropdown"
                          >
                            Change Status
                          </button>
                          <ul className="dropdown-menu">
                            {statusOptions.map(option => (
                              <li key={option.value}>
                                <button
                                  className="dropdown-item"
                                  onClick={() => handleStatusUpdate(task.id, option.value)}
                                  disabled={task.status === option.value}
                                >
                                  {option.label}
                                </button>
                              </li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
