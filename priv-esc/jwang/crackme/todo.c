#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include <unistd.h>

// Reads and prints contents of files in the TODO directory
void print_todos() {
    DIR *d;
    struct dirent *dir;
    d = opendir("/home/jhobberland/todo/");

    if (!d) {
        printf("No TODO directory found.\n");
        return;
    }

    printf("Your TODOs:\n");

    while ((dir = readdir(d)) != NULL) {
        if (dir->d_type == DT_REG) {
            char path[512];
            snprintf(path, sizeof(path), "/home/jhobberland/todo/%s", dir->d_name);

            FILE *f = fopen(path, "r");
            if (!f) continue;

            printf("---- %s ----\n", dir->d_name);

            char line[256];
            while (fgets(line, sizeof(line), f)) {
                printf("%s", line);
            }

            printf("\n");
            fclose(f);
        }
    }

    closedir(d);
}

// 🚨 Hidden dev feature (command injection)
void add_note_dir() {
    char name[128];
    char cmd[256];

    printf("[DEV] Enter directory name:\n");

    fgets(name, sizeof(name), stdin);
    name[strcspn(name, "\n")] = 0;

    snprintf(cmd, sizeof(cmd), "mkdir /home/jhobberland/todo/%s", name);

    // 🚨 Vulnerable to command injection
    system(cmd);

    printf("Directory created!\n");
}

// 🚨 Vulnerable function (stack overflow)
void get_username() {
    char buffer[64];

    printf("Enter your username to continue:\n");

    // 🚨 Overflow: reading way too much into small buffer
    fgets(buffer, 256, stdin);

    printf("Welcome, %s\n", buffer);
}

int main() {
    // 🔥 Privilege escalation to user 1002 (jhobberland)
    setgid(0);
    setuid(0);

    int choice;

    printf("==== TODO APP ====\n");
    printf("1. View TODOs\n");
    printf("> ");

    scanf("%d", &choice);
    getchar(); // consume newline

    if (choice == 1) {
        get_username();      // overflow happens here
        print_todos();
    } else {
        printf("Invalid option.\n");
    }

    return 0;
}
