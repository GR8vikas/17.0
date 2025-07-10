/** @odoo-module */

import { registry } from "@web/core/registry";
import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

class ProjectDashboard extends Component {
  setup() {
    this.orm = useService("orm");
    this.stateMapping = {
      '01_in_progress': 'In Progress',
      '02_changes_requested': 'Changes Requested',
      '03_approved': 'Approved',
      '1_done': 'Done',
      '1_canceled': 'Canceled',
      '04_waiting_normal': 'Waiting',
      'on_track': 'On Track',
      'at_risk': 'At Risk',
      'off_track': 'Off Track',
      'on_hold': 'On Hold',
      'to_define': 'Set Status',
      'done': 'Done',
      '1,New': 'New',
      '2,In Progress': 'In Progress',
      '3,Done': 'Done',
    };

    this.state = useState({
      projects: [],
      filteredProjects: [],
      filteredTasks: [],
      tasks: [],
      activeMenu: 'projects',
      activeCard: null,
      searchTerm: '',
      openTasks: [],
      selectedStatus: 'all',
      selectedMember: 'all',
      selectedTaskProject: 'all',
      selectedTaskAssignee: 'all',
      selectedTaskStatus: 'all',
      selectedTaskStages: 'all',
      overdueTasks: [],
      uniqueMembers: new Set(),
      uniqueTaskAssignees: new Set(),
      uniqueTaskStages: new Set(),
      projectsPage: 1,
      tasksPage: 1,
      itemsPerPage: 50,
      currentUser: null,
    });

    onWillStart(async () => {
      await this.fetchCurrentUser();
      await this.fetchProjects();
      await this.fetchTasks();
    });
  }

  async fetchCurrentUser() {
    const currentUser = await this.orm.searchRead(
      'res.users',
      [['id', '=', this.env.services.user.userId]],
      ['name', 'image_128']
    );
    this.state.currentUser = currentUser[0];
  }

  async fetchProjects() {
    this.state.projects = await this.orm.searchRead(
      'project.project',
      [['active', '=', true]],
      [
        'name',
        'user_id',
        'partner_id',
        'privacy_visibility',
        'last_update_status',
        'rating_active',
        'analytic_account_id',
        'task_count',
        'open_task_count',
        'closed_task_count',
      ]
    );

    for (let project of this.state.projects) {
      const tasks = await this.orm.searchRead(
        'project.task',
        [
          ['project_id', '=', project.id],
          ['display_in_project', '=', true],
          '|',
          ['state', 'in', ['1_done', '1_canceled']],
          ['stage_id.name', 'ilike', 'done']
        ],
        ['stage_id']
      );
      project.closed_task_count = tasks.length;
      project.open_task_count = project.task_count - project.closed_task_count;

      project.progress = project.task_count ? Math.round((project.closed_task_count / project.task_count) * 100) : 0;
    }

    this.state.projects = this.state.projects.map(project => ({
      ...project,
      stateLabel: this.stateMapping[project.last_update_status] || project.last_update_status,
    }));


    const startIndex = (this.state.projectsPage - 1) * this.state.itemsPerPage;
    const endIndex = startIndex + this.state.itemsPerPage;
    this.state.totalProjectPages = Math.ceil(this.state.projects.length / this.state.itemsPerPage);
    this.state.filteredProjects = this.state.projects.slice(startIndex, endIndex);


    const membersSet = new Set();
    this.state.projects.forEach(project => {
      if (project.user_id) {
        membersSet.add(JSON.stringify({ id: project.user_id[0], name: project.user_id[1] }));
      }
    });
    this.state.uniqueMembers = Array.from(membersSet).map(member => JSON.parse(member));

    console.log(this.state.projects);
  }

  async setActiveMenu(menu) {
    this.state.activeMenu = menu;
    this.state.activeCard = null;
    if (menu === 'tasks' && this.state.tasks.length === 0) {
      await this.fetchTasks();
    }
  }

  async fetchTasks() {
    this.state.tasks = await this.orm.searchRead(
      'project.task',
      [['display_in_project', '=', true]],
      [
        'name',
        'project_id',
        'user_ids',
        'state',
        'stage_id',
        'date_deadline',
        'priority'
      ]
    );

    const openTask = this.state.tasks.filter(task => {
      return !['1_done', '1_canceled'].includes(task.state) &&
        (!task.stage_id || !task.stage_id[1].toLowerCase().includes('done'));
    });
    this.state.openTasks = openTask;
    const userIds = [...new Set(this.state.tasks.flatMap(task => task.user_ids))];
    const users = userIds.length ? await this.orm.searchRead(
      'res.users',
      [['id', 'in', userIds]],
      ['name', 'image_128']
    ) : [];

    const usersMap = new Map(users.map(user => [user.id, user]));

    this.state.tasks = this.state.tasks.map(task => ({
      ...task,
      stateLabel: this.stateMapping[task.state] || task.state,
      stageLabal: this.stateMapping[task.stage_id] || task.stage_id,
      users: task.user_ids.map(userId => usersMap.get(userId)).filter(Boolean)
    }));


    const startIndex = (this.state.tasksPage - 1) * this.state.itemsPerPage;
    const endIndex = startIndex + this.state.itemsPerPage;
    this.state.totalTaskPages = Math.ceil(this.state.tasks.length / this.state.itemsPerPage);
    this.state.filteredTasks = this.state.tasks.slice(startIndex, endIndex);

    const assigneesSet = new Set();
    this.state.tasks.forEach(task => {
      if (task.users) {
        task.users.forEach(user => {
          if (user) {
            assigneesSet.add(JSON.stringify({ id: user.id, name: user.name }));
          }
        });
      }
    });
    this.state.uniqueTaskAssignees = Array.from(assigneesSet).map(assignee => JSON.parse(assignee));


    const stagesSet = new Set();
    this.state.tasks.forEach(task => {
      if (task.stage_id) {
        stagesSet.add(JSON.stringify({ id: task.stage_id[0], name: task.stage_id[1] }));
      }
    });
    this.state.uniqueTaskStages = Array.from(stagesSet).map(stage => JSON.parse(stage));
    const overdueTasks = this.state.tasks.filter(task => {
      return task.date_deadline && new Date(task.date_deadline) < new Date() &&
        !['1_done', '1_canceled'].includes(task.state) &&
        (!task.stage_id || !task.stage_id[1].toLowerCase().includes('done'));
    });
    this.state.overdueTasks = overdueTasks;

    console.log("Fetched tasks:", this.state.filteredTasks);
    console.log("Tasks with users:", this.state.tasks);
  }

  setStatusFilter(status) {
    this.state.selectedStatus = status;
    this.applyFilters();
  }

  setMemberFilter(memberId) {
    this.state.selectedMember = memberId;
    this.applyFilters();
  }

  setTaskProjectFilter(projectId) {
    this.state.selectedTaskProject = projectId;
    this.applyTaskFilters();
  }
  setTaskStatusFilter(status) {
    this.state.selectedTaskStatus = status;
    console.log("Setting task status filter to:", status);
    this.applyTaskFilters();
  }
  setTaskStageFilter(stageId) {
    this.state.selectedTaskStages = stageId;
    this.applyTaskFilters();
  }

  setTaskAssigneeFilter(userId) {
    this.state.selectedTaskAssignee = userId;
    this.applyTaskFilters();
  }

  resetAllTaskFilters() {
    this.state.selectedTaskProject = 'all';
    this.state.selectedTaskStatus = 'all';
    this.state.selectedTaskStages = 'all';
    this.state.selectedTaskAssignee = 'all';
    this.state.searchTerm = '';
    this.state.tasksPage = 1;
    this.applyTaskFilters();
    this.state.activeCard = 'total';
  }
  clearTaskFilters() {
    this.state.selectedTaskProject = 'all';
    this.state.selectedTaskStatus = 'all';
    this.state.selectedTaskStages = 'all';
    this.state.selectedTaskAssignee = 'all';
    this.state.selectedMember = 'all';
    this.state.selectedStatus = 'all';

    this.state.searchTerm = '';
    this.state.tasksPage = 1;
    this.state.activeCard = null;
    this.applyFilters();

    this.applyTaskFilters();
  }

  resetAllprojectFilters() {
    this.state.selectedMember = 'all';
    this.state.selectedStatus = 'all';

    this.state.searchTerm = '';
    this.state.tasksPage = 1;
    this.applyFilters();
  }

  OpenTaskFilters() {
    this.state.activeMenu = 'tasks';
    this.resetAllTaskFilters();
    this.state.activeCard = 'open';

    let filtered = this.state.tasks.filter(task => {
      return !['1_done', '1_canceled'].includes(task.state) &&
        (!task.stage_id || !task.stage_id[1].toLowerCase().includes('done'));
    });

    const startIndex = 0;
    const endIndex = this.state.itemsPerPage;
    this.state.tasksPage = 1;
    this.state.totalTaskPages = Math.ceil(filtered.length / this.state.itemsPerPage);
    this.state.filteredTasks = filtered.slice(startIndex, endIndex);
  }

  applyFilters() {
    let filtered = [...this.state.projects];

    if (this.state.selectedStatus !== 'all') {
      filtered = filtered.filter(project =>
        project.last_update_status === this.state.selectedStatus
      );
    }

    if (this.state.selectedMember !== 'all') {
      filtered = filtered.filter(project =>
        project.user_id[0] === this.state.selectedMember ||
        (project.additional_members && project.additional_members.some(m => m.id === this.state.selectedMember))
      );
    }

    if (this.state.searchTerm) {
      const searchTerm = this.state.searchTerm.toLowerCase();
      filtered = filtered.filter(project =>
        project.name.toLowerCase().includes(searchTerm) ||
        (project.partner_id && project.partner_id[1].toLowerCase().includes(searchTerm))
      );
    }

    const startIndex = (this.state.projectsPage - 1) * this.state.itemsPerPage;
    const endIndex = startIndex + this.state.itemsPerPage;
    this.state.totalProjectPages = Math.ceil(filtered.length / this.state.itemsPerPage);
    this.state.filteredProjects = filtered.slice(startIndex, endIndex);
  }

  applyTaskFilters() {
    let filtered = [...this.state.tasks];

    if (this.state.selectedTaskProject !== 'all') {
      filtered = filtered.filter(task =>
        task.project_id[0] === this.state.selectedTaskProject
      );
    }

    if (this.state.selectedTaskAssignee !== 'all') {
      filtered = filtered.filter(task =>
        task.user_ids.includes(this.state.selectedTaskAssignee)
      );
    }
    if (this.state.selectedTaskStatus !== 'all') {
      filtered = filtered.filter(task =>
        task.state.includes(this.state.selectedTaskStatus)
      );
    }

    if (this.state.selectedTaskStages !== 'all') {
      filtered = filtered.filter(task =>
        task.stage_id && task.stage_id[0] === this.state.selectedTaskStages
      );
    }

    if (this.state.searchTerm) {
      const searchTerm = this.state.searchTerm.toLowerCase();
      filtered = filtered.filter(task =>
        task.name.toLowerCase().includes(searchTerm) ||
        (task.project_id && task.project_id[1].toLowerCase().includes(searchTerm))
      );
    }

    const startIndex = (this.state.tasksPage - 1) * this.state.itemsPerPage;
    const endIndex = startIndex + this.state.itemsPerPage;
    this.state.totalTaskPages = Math.ceil(filtered.length / this.state.itemsPerPage);
    this.state.filteredTasks = filtered.slice(startIndex, endIndex);
  }

  setProjectPage(page) {
    this.state.projectsPage = page;
    this.applyFilters();
  }

  setTaskPage(page) {
    this.state.tasksPage = page;
    this.applyTaskFilters();
  }

  onSearchInput() {
    if (!this.state.searchTerm) {
      if (this.state.activeMenu === 'projects') {
        const startIndex = (this.state.projectsPage - 1) * this.state.itemsPerPage;
        const endIndex = startIndex + this.state.itemsPerPage;
        this.state.filteredProjects = this.state.projects.slice(startIndex, endIndex);
      } else {
        const startIndex = (this.state.tasksPage - 1) * this.state.itemsPerPage;
        const endIndex = startIndex + this.state.itemsPerPage;
        this.state.filteredTasks = this.state.tasks.slice(startIndex, endIndex);
      }
      return;
    }

    if (this.state.activeMenu === 'projects') {
      this.applyFilters();
    } else {
      this.applyTaskFilters();
    }
    console.log("Filtered projects:", this.state.filteredProjects);
    console.log("Filtered tasks:", this.state.filteredTasks);
  }

  async openProject(projectId) {
    const action = await this.orm.call(
      'project.project',
      'get_formview_action',
      [[projectId]]
    );
    this.env.services.action.doAction(action);
  }
  async openTask(taskId) {
    const action = await this.orm.call(
      'project.task',
      'get_formview_action',
      [[taskId]]
    );
    this.env.services.action.doAction(action);
  }

  showOverdueTasks() {
    this.state.activeMenu = 'tasks';

    this.resetAllTaskFilters();
    this.state.activeCard = 'overdue';

    let filtered = this.state.tasks.filter(task => {
      return task.date_deadline &&
        new Date(task.date_deadline) < new Date() &&
        !['1_done', '1_canceled'].includes(task.state) &&
        (!task.stage_id || !task.stage_id[1].toLowerCase().includes('done'));

    });

    const startIndex = 0;
    const endIndex = this.state.itemsPerPage;
    this.state.tasksPage = 1;
    this.state.totalTaskPages = Math.ceil(filtered.length / this.state.itemsPerPage);
    this.state.filteredTasks = filtered.slice(startIndex, endIndex);
  }

  setActiveCard(cardName) {
    this.state.activeCard = cardName;
    if (this.state.activeMenu === 'tasks') {
      if (cardName === 'total') {
        this.resetAllTaskFilters();
      } else if (cardName === 'open') {
        this.OpenTaskFilters();
      } else if (cardName === 'overdue') {
        this.showOverdueTasks();
      }
    } else {
      this.resetAllprojectFilters();
    }
  }
}

ProjectDashboard.template = 'pms_dashboard.Dashboard';

registry.category("actions").add("action_project_dashboard", ProjectDashboard);
