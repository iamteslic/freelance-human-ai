package ru.example.tasks

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val items = listOf(
            Task("Проверить заказ", "В работе"),
            Task("Собрать отчёт", "Готово"),
            Task("Позвонить клиенту", "Новое")
        )

        val list = findViewById<RecyclerView>(R.id.taskList)
        list.layoutManager = LinearLayoutManager(this)
        list.adapter = TaskAdapter(items)
    }
}

data class Task(val title: String, val status: String)
